from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from time import perf_counter
from typing import Any, Callable
import json

from src.config import Settings, get_settings
from src.db.mongo import get_mongo_client
from src.db.postgres import (
    create_database_if_not_exists,
    execute_sql_file,
    fetch_scalar,
)
from src.extract.discovery import sync_required_files
from src.extract.mongo import extract_mongo_sources
from src.extract.postgres import extract_relational_sources
from src.load.dw import load_dw
from src.load.mongo_seed import seed_mongo_sources
from src.load.source_postgres import load_relational_sources
from src.transform.integrate import integrate_sources
from src.utils.logging_utils import configure_logging
from src.validation import validate_pipeline


@dataclass(slots=True)
class StepResult:
    name: str
    duration_seconds: float
    details: dict[str, Any] = field(default_factory=dict)


def _run_step(logger, name: str, func: Callable[..., dict[str, Any]], *args, **kwargs) -> StepResult:
    start = perf_counter()
    logger.info("Iniciando paso: %s", name)
    details = func(*args, **kwargs)
    duration_seconds = perf_counter() - start
    logger.info("Paso completado: %s en %.2fs | %s", name, duration_seconds, details)
    return StepResult(name=name, duration_seconds=duration_seconds, details=details)


def get_logger(settings: Settings):
    return configure_logging(settings.log_dir, settings.log_level)


def sync_datasets(settings: Settings) -> dict[str, str]:
    synced = sync_required_files(settings, overwrite=False)
    return {filename: str(path.relative_to(settings.repo_root)) for filename, path in synced.items()}


def check_postgres_connection(settings: Settings) -> dict[str, Any]:
    create_database_if_not_exists(settings, settings.postgres_admin_db)
    version = fetch_scalar(settings, settings.postgres_admin_db, "SELECT version()")
    return {"database": settings.postgres_admin_db, "version": str(version)}


def check_mongo_connection(settings: Settings) -> dict[str, Any]:
    client = get_mongo_client(settings)
    try:
        ping = client.admin.command("ping")
        return {"mongo_db": settings.mongo_db, "ping_ok": bool(ping.get("ok"))}
    finally:
        client.close()


def initialize_postgres(settings: Settings) -> dict[str, Any]:
    for database in (settings.src_db_name, settings.dw_db_name, settings.airflow_db_name):
        create_database_if_not_exists(settings, database)
    execute_sql_file(settings, settings.src_db_name, settings.source_sql_path)
    execute_sql_file(settings, settings.dw_db_name, settings.dw_sql_path)
    return {
        "src_db_name": settings.src_db_name,
        "dw_db_name": settings.dw_db_name,
        "airflow_db_name": settings.airflow_db_name,
    }


def seed_relational(settings: Settings) -> dict[str, Any]:
    synced = sync_required_files(settings, overwrite=False)
    return load_relational_sources(
        settings,
        synced["pais_envejecimiento.csv"],
        synced["pais_poblacion.csv"],
    )


def seed_mongo(settings: Settings, force_reload: bool | None = None) -> dict[str, Any]:
    synced = sync_required_files(settings, overwrite=False)
    mongo_paths = {
        filename: path
        for filename, path in synced.items()
        if filename.endswith(".json")
    }
    return seed_mongo_sources(settings, mongo_paths, force_reload=force_reload)


def run_programming_etl(
    settings: Settings | None = None,
    prepare_relational: bool = True,
    prepare_mongo_sources: bool = False,
    mongo_force_reload: bool | None = None,
) -> dict[str, Any]:
    settings = settings or get_settings()
    logger = get_logger(settings)

    steps: list[StepResult] = []
    steps.append(_run_step(logger, "sync_datasets", sync_datasets, settings))
    steps.append(_run_step(logger, "check_postgres_connection", check_postgres_connection, settings))
    if prepare_relational or prepare_mongo_sources:
        steps.append(_run_step(logger, "initialize_postgres", initialize_postgres, settings))
    if prepare_relational:
        steps.append(_run_step(logger, "seed_relational", seed_relational, settings))
    steps.append(_run_step(logger, "check_mongo_connection", check_mongo_connection, settings))
    if prepare_mongo_sources:
        steps.append(
            _run_step(
                logger,
                "seed_mongo",
                seed_mongo,
                settings,
                mongo_force_reload,
            )
        )

    extract_start = perf_counter()
    pais_envejecimiento_df, pais_poblacion_df = extract_relational_sources(settings)
    costos_df, big_mac_df = extract_mongo_sources(settings)
    extract_duration = perf_counter() - extract_start
    logger.info(
        "Extraccion completada en %.2fs | relacional=(%s,%s) mongo=(%s,%s)",
        extract_duration,
        len(pais_envejecimiento_df),
        len(pais_poblacion_df),
        len(costos_df),
        len(big_mac_df),
    )

    transform_start = perf_counter()
    integrated_df, transform_metrics = integrate_sources(
        pais_envejecimiento_df,
        pais_poblacion_df,
        costos_df,
        big_mac_df,
        logger,
    )
    transform_duration = perf_counter() - transform_start
    logger.info("Transformacion completada en %.2fs", transform_duration)

    load_step = _run_step(logger, "load_dw", load_dw, settings, integrated_df)
    verify_step = _run_step(logger, "validate_pipeline", validate_pipeline, settings)

    summary = {
        "steps": [
            {
                "name": step.name,
                "duration_seconds": round(step.duration_seconds, 2),
                "details": step.details,
            }
            for step in steps
        ],
        "extract_duration_seconds": round(extract_duration, 2),
        "transform_duration_seconds": round(transform_duration, 2),
        "transform_metrics": transform_metrics,
        "dw_load": load_step.details,
        "validation": verify_step.details,
    }
    summary_path = settings.log_dir / "last_python_etl_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    logger.info("Resumen del ETL escrito en %s", summary_path)
    return summary
