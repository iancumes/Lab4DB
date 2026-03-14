from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import Settings
from src.db.postgres import bulk_insert_dataframe, create_engine_for_db, execute_sql_file


def _read_csv(csv_path: Path) -> pd.DataFrame:
    return pd.read_csv(csv_path)


def _clean_envejecimiento(df: pd.DataFrame) -> pd.DataFrame:
    frame = df.copy()
    frame["id_pais"] = pd.to_numeric(frame["id_pais"], errors="raise").astype(int)
    frame["nombre_pais"] = frame["nombre_pais"].astype(str).str.strip()
    for column in ["capital", "continente", "region"]:
        frame[column] = frame[column].astype("string").str.strip()
        frame.loc[frame[column] == "", column] = pd.NA
    frame["poblacion"] = pd.to_numeric(frame["poblacion"], errors="coerce").astype("Int64")
    frame["tasa_de_envejecimiento"] = pd.to_numeric(
        frame["tasa_de_envejecimiento"], errors="coerce"
    )
    return frame


def _clean_poblacion(df: pd.DataFrame) -> pd.DataFrame:
    frame = df.copy()
    frame["_id"] = frame["_id"].astype(str).str.strip()
    frame["continente"] = frame["continente"].astype(str).str.strip()
    frame["pais"] = frame["pais"].astype(str).str.strip()
    frame["poblacion"] = pd.to_numeric(frame["poblacion"], errors="coerce").astype("Int64")
    numeric_columns = [
        "costo_bajo_hospedaje",
        "costo_promedio_comida",
        "costo_bajo_transporte",
        "costo_promedio_entretenimiento",
    ]
    for column in numeric_columns:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    return frame


def load_relational_sources(
    settings: Settings,
    pais_envejecimiento_path: Path,
    pais_poblacion_path: Path,
) -> dict[str, int]:
    execute_sql_file(settings, settings.src_db_name, settings.source_sql_path)

    pais_envejecimiento = _clean_envejecimiento(_read_csv(pais_envejecimiento_path))
    pais_poblacion = _clean_poblacion(_read_csv(pais_poblacion_path))

    engine = create_engine_for_db(settings, settings.src_db_name)
    try:
        with engine.begin() as connection:
            connection.exec_driver_sql("TRUNCATE TABLE public.pais_envejecimiento")
            connection.exec_driver_sql("TRUNCATE TABLE public.pais_poblacion")
    finally:
        engine.dispose()

    bulk_insert_dataframe(
        settings,
        settings.src_db_name,
        "public",
        "pais_envejecimiento",
        pais_envejecimiento,
    )
    bulk_insert_dataframe(
        settings,
        settings.src_db_name,
        "public",
        "pais_poblacion",
        pais_poblacion,
    )

    return {
        "pais_envejecimiento_rows": int(len(pais_envejecimiento)),
        "pais_poblacion_rows": int(len(pais_poblacion)),
    }
