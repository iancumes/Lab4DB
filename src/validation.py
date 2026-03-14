from __future__ import annotations

from typing import Any

from src.config import Settings
from src.db.mongo import get_mongo_client
from src.db.postgres import (
    database_exists,
    fetch_scalar,
    table_exists,
)


def _postgres_count(settings: Settings, database: str, query: str) -> int:
    return int(fetch_scalar(settings, database, query) or 0)


def validate_source_postgres(settings: Settings) -> dict[str, Any]:
    result = {
        "database_exists": database_exists(settings, settings.src_db_name),
        "pais_envejecimiento_exists": table_exists(
            settings, settings.src_db_name, "public", "pais_envejecimiento"
        ),
        "pais_poblacion_exists": table_exists(
            settings, settings.src_db_name, "public", "pais_poblacion"
        ),
    }
    if result["database_exists"] and result["pais_envejecimiento_exists"]:
        result["pais_envejecimiento_rows"] = _postgres_count(
            settings,
            settings.src_db_name,
            "SELECT COUNT(*) FROM public.pais_envejecimiento",
        )
    if result["database_exists"] and result["pais_poblacion_exists"]:
        result["pais_poblacion_rows"] = _postgres_count(
            settings,
            settings.src_db_name,
            "SELECT COUNT(*) FROM public.pais_poblacion",
        )
    return result


def validate_mongo(settings: Settings) -> dict[str, Any]:
    client = get_mongo_client(settings)
    try:
        database = client[settings.mongo_db]
        collection_names = sorted(database.list_collection_names())
        counts = {
            collection_name: int(database[collection_name].count_documents({}))
            for collection_name in collection_names
        }
        return {
            "database": settings.mongo_db,
            "collections": collection_names,
            "counts": counts,
        }
    finally:
        client.close()


def validate_dw(settings: Settings) -> dict[str, Any]:
    view_exists = bool(
        fetch_scalar(
            settings,
            settings.dw_db_name,
            """
            SELECT EXISTS (
                SELECT 1
                FROM information_schema.views
                WHERE table_schema = 'dw'
                  AND table_name = 'vw_resumen_pais'
            )
            """,
        )
    ) if database_exists(settings, settings.dw_db_name) else False

    result = {
        "database_exists": database_exists(settings, settings.dw_db_name),
        "stg_exists": table_exists(settings, settings.dw_db_name, "dw", "stg_pais_integrado"),
        "dim_exists": table_exists(settings, settings.dw_db_name, "dw", "dim_pais"),
        "fact_exists": table_exists(
            settings, settings.dw_db_name, "dw", "fact_indicadores_pais"
        ),
        "view_exists": view_exists,
    }

    if result["database_exists"] and result["stg_exists"]:
        result["stg_count"] = _postgres_count(
            settings, settings.dw_db_name, "SELECT COUNT(*) FROM dw.stg_pais_integrado"
        )
        result["stg_duplicates"] = _postgres_count(
            settings,
            settings.dw_db_name,
            """
            SELECT COUNT(*)
            FROM (
                SELECT pais
                FROM dw.stg_pais_integrado
                GROUP BY pais
                HAVING COUNT(*) > 1
            ) duplicates
            """,
        )
    if result["database_exists"] and result["dim_exists"]:
        result["dim_count"] = _postgres_count(
            settings, settings.dw_db_name, "SELECT COUNT(*) FROM dw.dim_pais"
        )
    if result["database_exists"] and result["fact_exists"]:
        result["fact_count"] = _postgres_count(
            settings, settings.dw_db_name, "SELECT COUNT(*) FROM dw.fact_indicadores_pais"
        )

    if result.get("stg_exists") and result.get("fact_exists"):
        result["orphan_facts"] = _postgres_count(
            settings,
            settings.dw_db_name,
            """
            SELECT COUNT(*)
            FROM dw.fact_indicadores_pais f
            LEFT JOIN dw.dim_pais d ON d.pais_sk = f.pais_sk
            WHERE d.pais_sk IS NULL
            """,
        )
    return result


def validate_pipeline(settings: Settings) -> dict[str, Any]:
    source = validate_source_postgres(settings)
    mongo = validate_mongo(settings)
    dw = validate_dw(settings)
    return {
        "source_postgres": source,
        "mongo": mongo,
        "dw": dw,
    }
