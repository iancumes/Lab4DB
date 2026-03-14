from __future__ import annotations

from datetime import datetime, timedelta
import json

from airflow.decorators import dag, task
from airflow.operators.python import get_current_context

from src.config import get_settings
from src.extract.mongo import extract_mongo_sources
from src.extract.postgres import extract_relational_sources
from src.load.dw import load_dw
from src.pipeline import (
    check_mongo_connection,
    check_postgres_connection,
    get_logger,
    initialize_postgres,
    seed_mongo,
    seed_relational,
    sync_datasets,
)
from src.transform.integrate import integrate_sources
from src.validation import validate_pipeline


DEFAULT_ARGS = {
    "owner": "lab4db",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}


@dag(
    dag_id="lab_turismo_etl",
    description="ETL del laboratorio SQL + NoSQL usando Airflow.",
    default_args=DEFAULT_ARGS,
    start_date=datetime(2026, 1, 1),
    schedule="0 */12 * * *",
    catchup=False,
    max_active_runs=1,
    tags=["lab4", "sql", "nosql", "etl"],
)
def lab_turismo_etl():
    @task
    def sync_datasets_task() -> dict:
        settings = get_settings()
        return sync_datasets(settings)

    @task
    def check_postgres_task() -> dict:
        settings = get_settings()
        return check_postgres_connection(settings)

    @task
    def check_mongo_task() -> dict:
        settings = get_settings()
        return check_mongo_connection(settings)

    @task
    def initialize_postgres_task() -> dict:
        settings = get_settings()
        return initialize_postgres(settings)

    @task
    def seed_relational_task() -> dict:
        settings = get_settings()
        return seed_relational(settings)

    @task
    def seed_mongo_task() -> dict:
        settings = get_settings()
        context = get_current_context()
        dag_run = context.get("dag_run")
        dag_conf = dag_run.conf if dag_run else {}
        force_reload = bool(dag_conf.get("mongo_force_reload", False))
        return seed_mongo(settings, force_reload=force_reload)

    @task
    def extract_transform_load_task() -> dict:
        settings = get_settings()
        logger = get_logger(settings)
        pais_envejecimiento_df, pais_poblacion_df = extract_relational_sources(settings)
        costos_df, big_mac_df = extract_mongo_sources(settings)
        integrated_df, transform_metrics = integrate_sources(
            pais_envejecimiento_df,
            pais_poblacion_df,
            costos_df,
            big_mac_df,
            logger,
        )
        dw_metrics = load_dw(settings, integrated_df)
        summary = {
            "rows_envejecimiento": int(len(pais_envejecimiento_df)),
            "rows_poblacion": int(len(pais_poblacion_df)),
            "rows_costos": int(len(costos_df)),
            "rows_big_mac": int(len(big_mac_df)),
            "rows_integrated": int(len(integrated_df)),
            "transform_metrics": transform_metrics,
            "dw_metrics": dw_metrics,
        }
        logger.info("Resumen ETL Airflow: %s", json.dumps(summary, default=str))
        return summary

    @task
    def validate_task() -> dict:
        settings = get_settings()
        return validate_pipeline(settings)

    synced = sync_datasets_task()
    postgres_ok = check_postgres_task()
    mongo_ok = check_mongo_task()
    postgres_init = initialize_postgres_task()
    sql_seed = seed_relational_task()
    mongo_seed = seed_mongo_task()
    dw_refresh = extract_transform_load_task()
    validation = validate_task()

    synced >> postgres_ok >> postgres_init >> sql_seed >> dw_refresh >> validation
    synced >> mongo_ok >> mongo_seed >> dw_refresh


dag = lab_turismo_etl()
