from __future__ import annotations

from datetime import datetime, timezone
import logging

import pandas as pd

from src.transform.cleaning import (
    coalesce_columns,
    standardize_big_mac,
    standardize_costos_mongo,
    standardize_pais_envejecimiento,
    standardize_pais_poblacion,
)


FINAL_COLUMNS = [
    "pais",
    "capital",
    "continente",
    "region",
    "poblacion",
    "tasa_de_envejecimiento",
    "precio_big_mac_usd",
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
    "costo_total_bajo_usd",
    "costo_total_promedio_usd",
    "costo_total_alto_usd",
    "fecha_carga",
]


def _log_unmatched(
    logger: logging.Logger,
    source_name: str,
    source_keys: set[str],
    target_name: str,
    target_keys: set[str],
) -> list[str]:
    unmatched = sorted(source_keys - target_keys)
    if unmatched:
        logger.warning(
            "Paises no emparejados %s -> %s: %s",
            source_name,
            target_name,
            unmatched,
        )
    else:
        logger.info("No hubo paises huerfanos entre %s y %s.", source_name, target_name)
    return unmatched


def integrate_sources(
    pais_envejecimiento_df: pd.DataFrame,
    pais_poblacion_df: pd.DataFrame,
    costos_df: pd.DataFrame,
    big_mac_df: pd.DataFrame,
    logger: logging.Logger,
    loaded_at: datetime | None = None,
) -> tuple[pd.DataFrame, dict]:
    envejecimiento = standardize_pais_envejecimiento(pais_envejecimiento_df).add_prefix("env_")
    poblacion = standardize_pais_poblacion(pais_poblacion_df).add_prefix("pob_")
    costos = standardize_costos_mongo(costos_df).add_prefix("mongo_")
    big_mac = standardize_big_mac(big_mac_df).add_prefix("bm_")

    source_keys = {
        "envejecimiento": set(envejecimiento["env_pais_key"].dropna()),
        "poblacion": set(poblacion["pob_pais_key"].dropna()),
        "costos": set(costos["mongo_pais_key"].dropna()),
        "big_mac": set(big_mac["bm_pais_key"].dropna()),
    }

    unmatched = {
        "envejecimiento_vs_poblacion": _log_unmatched(
            logger, "envejecimiento", source_keys["envejecimiento"], "poblacion", source_keys["poblacion"]
        ),
        "costos_vs_poblacion": _log_unmatched(
            logger, "costos", source_keys["costos"], "poblacion", source_keys["poblacion"]
        ),
        "big_mac_vs_costos": _log_unmatched(
            logger, "big_mac", source_keys["big_mac"], "costos", source_keys["costos"]
        ),
    }

    all_keys = sorted(set().union(*source_keys.values()))
    integrated = pd.DataFrame({"pais_key": all_keys})
    integrated = integrated.merge(
        envejecimiento.rename(columns={"env_pais_key": "pais_key"}),
        how="left",
        on="pais_key",
    )
    integrated = integrated.merge(
        poblacion.rename(columns={"pob_pais_key": "pais_key"}),
        how="left",
        on="pais_key",
    )
    integrated = integrated.merge(
        costos.rename(columns={"mongo_pais_key": "pais_key"}),
        how="left",
        on="pais_key",
    )
    integrated = integrated.merge(
        big_mac.rename(columns={"bm_pais_key": "pais_key"}),
        how="left",
        on="pais_key",
    )

    integrated["pais"] = coalesce_columns(
        integrated, ["mongo_pais", "pob_pais", "env_pais", "bm_pais"]
    )
    integrated["capital"] = coalesce_columns(integrated, ["mongo_capital", "env_capital"])
    integrated["continente"] = coalesce_columns(
        integrated,
        ["mongo_continente", "pob_continente", "env_continente", "bm_continente"],
    )
    integrated["region"] = coalesce_columns(integrated, ["mongo_region", "env_region"])
    integrated["poblacion"] = coalesce_columns(
        integrated, ["pob_poblacion", "mongo_poblacion", "env_poblacion"]
    )
    integrated["tasa_de_envejecimiento"] = integrated["env_tasa_de_envejecimiento"]
    integrated["precio_big_mac_usd"] = integrated["bm_precio_big_mac_usd"]

    direct_numeric_columns = [
        "mongo_hospedaje_bajo_usd",
        "mongo_hospedaje_promedio_usd",
        "mongo_hospedaje_alto_usd",
        "mongo_comida_bajo_usd",
        "mongo_comida_promedio_usd",
        "mongo_comida_alto_usd",
        "mongo_transporte_bajo_usd",
        "mongo_transporte_promedio_usd",
        "mongo_transporte_alto_usd",
        "mongo_entretenimiento_bajo_usd",
        "mongo_entretenimiento_promedio_usd",
        "mongo_entretenimiento_alto_usd",
    ]
    rename_map = {
        "mongo_hospedaje_bajo_usd": "hospedaje_bajo_usd",
        "mongo_hospedaje_promedio_usd": "hospedaje_promedio_usd",
        "mongo_hospedaje_alto_usd": "hospedaje_alto_usd",
        "mongo_comida_bajo_usd": "comida_bajo_usd",
        "mongo_comida_promedio_usd": "comida_promedio_usd",
        "mongo_comida_alto_usd": "comida_alto_usd",
        "mongo_transporte_bajo_usd": "transporte_bajo_usd",
        "mongo_transporte_promedio_usd": "transporte_promedio_usd",
        "mongo_transporte_alto_usd": "transporte_alto_usd",
        "mongo_entretenimiento_bajo_usd": "entretenimiento_bajo_usd",
        "mongo_entretenimiento_promedio_usd": "entretenimiento_promedio_usd",
        "mongo_entretenimiento_alto_usd": "entretenimiento_alto_usd",
    }
    integrated = integrated.rename(columns=rename_map)

    for column in [
        "precio_big_mac_usd",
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
        "tasa_de_envejecimiento",
    ]:
        integrated[column] = pd.to_numeric(integrated[column], errors="coerce")

    integrated["poblacion"] = pd.to_numeric(
        integrated["poblacion"], errors="coerce"
    ).astype("Int64")

    integrated["costo_total_bajo_usd"] = integrated[
        [
            "hospedaje_bajo_usd",
            "comida_bajo_usd",
            "transporte_bajo_usd",
            "entretenimiento_bajo_usd",
        ]
    ].sum(axis=1, min_count=4)
    integrated["costo_total_promedio_usd"] = integrated[
        [
            "hospedaje_promedio_usd",
            "comida_promedio_usd",
            "transporte_promedio_usd",
            "entretenimiento_promedio_usd",
        ]
    ].sum(axis=1, min_count=4)
    integrated["costo_total_alto_usd"] = integrated[
        [
            "hospedaje_alto_usd",
            "comida_alto_usd",
            "transporte_alto_usd",
            "entretenimiento_alto_usd",
        ]
    ].sum(axis=1, min_count=4)

    load_timestamp = loaded_at or datetime.now(timezone.utc)
    integrated["fecha_carga"] = pd.Timestamp(load_timestamp)
    integrated = integrated[FINAL_COLUMNS].sort_values("pais").reset_index(drop=True)

    duplicate_count = int(integrated["pais"].duplicated().sum())
    if duplicate_count:
        raise ValueError(
            f"Se detectaron {duplicate_count} paises duplicados en la integracion."
        )

    metrics = {
        "rows_envejecimiento": int(len(pais_envejecimiento_df)),
        "rows_poblacion": int(len(pais_poblacion_df)),
        "rows_costos": int(len(costos_df)),
        "rows_big_mac": int(len(big_mac_df)),
        "rows_integrated": int(len(integrated)),
        "duplicate_countries": duplicate_count,
        "unmatched": unmatched,
        "missing_capital": int(integrated["capital"].isna().sum()),
        "missing_region": int(integrated["region"].isna().sum()),
        "missing_big_mac": int(integrated["precio_big_mac_usd"].isna().sum()),
    }
    return integrated, metrics
