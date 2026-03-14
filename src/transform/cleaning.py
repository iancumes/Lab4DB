from __future__ import annotations

from typing import Iterable
import unicodedata

import pandas as pd


def normalize_text(value: object) -> str | None:
    if value is None or pd.isna(value):
        return None
    text = " ".join(str(value).strip().split())
    if not text:
        return None
    return text


def normalize_country_key(value: object) -> str | None:
    text = normalize_text(value)
    if text is None:
        return None
    normalized = unicodedata.normalize("NFKD", text)
    normalized = "".join(
        character for character in normalized if not unicodedata.combining(character)
    )
    return normalized.casefold()


def to_numeric_series(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def coalesce_columns(frame: pd.DataFrame, columns: Iterable[str]) -> pd.Series:
    ordered = [column for column in columns if column in frame.columns]
    if not ordered:
        return pd.Series([None] * len(frame), index=frame.index)
    result = frame[ordered[0]]
    for column in ordered[1:]:
        result = result.combine_first(frame[column])
    return result


def standardize_pais_envejecimiento(df: pd.DataFrame) -> pd.DataFrame:
    frame = df.copy()
    frame = frame.rename(columns={"nombre_pais": "pais"})
    text_columns = ["pais", "capital", "continente", "region"]
    for column in text_columns:
        frame[column] = frame[column].map(normalize_text)
    frame["poblacion"] = to_numeric_series(frame["poblacion"]).astype("Int64")
    frame["tasa_de_envejecimiento"] = to_numeric_series(frame["tasa_de_envejecimiento"])
    frame["pais_key"] = frame["pais"].map(normalize_country_key)
    return frame[
        [
            "pais_key",
            "pais",
            "capital",
            "continente",
            "region",
            "poblacion",
            "tasa_de_envejecimiento",
        ]
    ]


def standardize_pais_poblacion(df: pd.DataFrame) -> pd.DataFrame:
    frame = df.copy()
    for column in ["pais", "continente"]:
        frame[column] = frame[column].map(normalize_text)
    frame["poblacion"] = to_numeric_series(frame["poblacion"]).astype("Int64")
    frame["pais_key"] = frame["pais"].map(normalize_country_key)
    return frame[
        [
            "pais_key",
            "pais",
            "continente",
            "poblacion",
            "costo_bajo_hospedaje",
            "costo_promedio_comida",
            "costo_bajo_transporte",
            "costo_promedio_entretenimiento",
        ]
    ]


def standardize_costos_mongo(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(
            columns=[
                "pais_key",
                "pais",
                "capital",
                "continente",
                "region",
                "poblacion",
                "hospedaje_bajo_usd",
                "hospedaje_promedio_usd",
                "hospedaje_alto_usd",
                "comida_bajo_usd",
                "comida_promedio_usd",
                "comida_alto_usd",
                "transporte_bajo_usd",
                "transporte_promedio_usd",
                "transporte_alto_usd",
                "entretenimiento_bajo_usd",
                "entretenimiento_promedio_usd",
                "entretenimiento_alto_usd",
                "source_collection",
            ]
        )

    frame = pd.json_normalize(df.to_dict(orient="records"), sep=".")
    frame = frame.rename(
        columns={
            "continente": "continente",
            "región": "region",
            "país": "pais",
            "capital": "capital",
            "población": "poblacion",
            "costos_diarios_estimados_en_dólares.hospedaje.precio_bajo_usd": "hospedaje_bajo_usd",
            "costos_diarios_estimados_en_dólares.hospedaje.precio_promedio_usd": "hospedaje_promedio_usd",
            "costos_diarios_estimados_en_dólares.hospedaje.precio_alto_usd": "hospedaje_alto_usd",
            "costos_diarios_estimados_en_dólares.comida.precio_bajo_usd": "comida_bajo_usd",
            "costos_diarios_estimados_en_dólares.comida.precio_promedio_usd": "comida_promedio_usd",
            "costos_diarios_estimados_en_dólares.comida.precio_alto_usd": "comida_alto_usd",
            "costos_diarios_estimados_en_dólares.transporte.precio_bajo_usd": "transporte_bajo_usd",
            "costos_diarios_estimados_en_dólares.transporte.precio_promedio_usd": "transporte_promedio_usd",
            "costos_diarios_estimados_en_dólares.transporte.precio_alto_usd": "transporte_alto_usd",
            "costos_diarios_estimados_en_dólares.entretenimiento.precio_bajo_usd": "entretenimiento_bajo_usd",
            "costos_diarios_estimados_en_dólares.entretenimiento.precio_promedio_usd": "entretenimiento_promedio_usd",
            "costos_diarios_estimados_en_dólares.entretenimiento.precio_alto_usd": "entretenimiento_alto_usd",
        }
    )
    for column in ["pais", "capital", "continente", "region"]:
        frame[column] = frame[column].map(normalize_text)
    if "source_collection" not in frame.columns:
        frame["source_collection"] = None
    frame["poblacion"] = to_numeric_series(frame["poblacion"]).astype("Int64")
    numeric_columns = [
        "hospedaje_bajo_usd",
        "hospedaje_promedio_usd",
        "hospedaje_alto_usd",
        "comida_bajo_usd",
        "comida_promedio_usd",
        "comida_alto_usd",
        "transporte_bajo_usd",
        "transporte_promedio_usd",
        "transporte_alto_usd",
        "entretenimiento_bajo_usd",
        "entretenimiento_promedio_usd",
        "entretenimiento_alto_usd",
    ]
    for column in numeric_columns:
        frame[column] = to_numeric_series(frame[column])
    frame["pais_key"] = frame["pais"].map(normalize_country_key)
    return frame[
        [
            "pais_key",
            "pais",
            "capital",
            "continente",
            "region",
            "poblacion",
            "hospedaje_bajo_usd",
            "hospedaje_promedio_usd",
            "hospedaje_alto_usd",
            "comida_bajo_usd",
            "comida_promedio_usd",
            "comida_alto_usd",
            "transporte_bajo_usd",
            "transporte_promedio_usd",
            "transporte_alto_usd",
            "entretenimiento_bajo_usd",
            "entretenimiento_promedio_usd",
            "entretenimiento_alto_usd",
            "source_collection",
        ]
    ]


def standardize_big_mac(df: pd.DataFrame) -> pd.DataFrame:
    frame = df.copy()
    frame = frame.rename(columns={"país": "pais"})
    for column in ["pais", "continente"]:
        frame[column] = frame[column].map(normalize_text)
    frame["precio_big_mac_usd"] = to_numeric_series(frame["precio_big_mac_usd"])
    frame["pais_key"] = frame["pais"].map(normalize_country_key)
    return frame[["pais_key", "pais", "continente", "precio_big_mac_usd"]]
