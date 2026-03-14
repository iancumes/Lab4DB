from __future__ import annotations

import pandas as pd

from src.config import Settings
from src.db.postgres import (
    bulk_insert_dataframe,
    create_engine_for_db,
    execute_sql_file,
    fetch_scalar,
)


def load_dw(settings: Settings, integrated_df: pd.DataFrame) -> dict[str, int]:
    execute_sql_file(settings, settings.dw_db_name, settings.dw_sql_path)

    engine = create_engine_for_db(settings, settings.dw_db_name)
    try:
        with engine.begin() as connection:
            connection.exec_driver_sql("TRUNCATE TABLE dw.stg_pais_integrado")
    finally:
        engine.dispose()

    bulk_insert_dataframe(
        settings,
        settings.dw_db_name,
        "dw",
        "stg_pais_integrado",
        integrated_df,
    )

    execute_sql_file(settings, settings.dw_db_name, settings.refresh_dw_sql_path)
    return {
        "stg_pais_integrado_rows": int(
            fetch_scalar(
                settings,
                settings.dw_db_name,
                "SELECT COUNT(*) FROM dw.stg_pais_integrado",
            )
        ),
        "dim_pais_rows": int(
            fetch_scalar(settings, settings.dw_db_name, "SELECT COUNT(*) FROM dw.dim_pais")
        ),
        "fact_indicadores_pais_rows": int(
            fetch_scalar(
                settings,
                settings.dw_db_name,
                "SELECT COUNT(*) FROM dw.fact_indicadores_pais",
            )
        ),
    }
