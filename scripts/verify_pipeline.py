#!/usr/bin/env python3
from __future__ import annotations

import json
import sys

from src.config import get_settings
from src.extract.mongo import extract_mongo_sources
from src.extract.postgres import extract_relational_sources
from src.pipeline import get_logger
from src.transform.integrate import integrate_sources
from src.validation import validate_pipeline


def main() -> None:
    settings = get_settings()
    logger = get_logger(settings)
    report = validate_pipeline(settings)
    failures: list[str] = []

    source = report["source_postgres"]
    mongo = report["mongo"]
    dw = report["dw"]

    if not source.get("database_exists"):
        failures.append("La base fuente src_relacional no existe.")
    if source.get("pais_envejecimiento_rows", 0) <= 0:
        failures.append("La tabla public.pais_envejecimiento no contiene filas.")
    if source.get("pais_poblacion_rows", 0) <= 0:
        failures.append("La tabla public.pais_poblacion no contiene filas.")

    mongo_counts = mongo.get("counts", {})
    mongo_cost_total = sum(
        count for name, count in mongo_counts.items() if name.startswith("costos_turisticos_")
    )
    if mongo_cost_total <= 0:
        failures.append("No hay documentos en las colecciones costos_turisticos_* de MongoDB Atlas.")
    if mongo_counts.get("paises_mundo_big_mac", 0) <= 0:
        failures.append("La coleccion paises_mundo_big_mac no contiene documentos.")

    if dw.get("stg_count", 0) <= 0:
        failures.append("dw.stg_pais_integrado no contiene filas.")
    if dw.get("dim_count", 0) <= 0:
        failures.append("dw.dim_pais no contiene filas.")
    if dw.get("fact_count", 0) <= 0:
        failures.append("dw.fact_indicadores_pais no contiene filas.")
    if dw.get("stg_duplicates", 0) != 0:
        failures.append("Hay paises duplicados en dw.stg_pais_integrado.")
    if dw.get("orphan_facts", 0) != 0:
        failures.append("Hay hechos sin dimension relacionada en dw.fact_indicadores_pais.")
    if dw.get("stg_count") != dw.get("dim_count"):
        failures.append("dw.stg_pais_integrado y dw.dim_pais no tienen la misma cantidad de paises.")
    if dw.get("stg_count") != dw.get("fact_count"):
        failures.append("dw.stg_pais_integrado y dw.fact_indicadores_pais no tienen la misma cantidad de filas.")

    pais_envejecimiento_df, pais_poblacion_df = extract_relational_sources(settings)
    costos_df, big_mac_df = extract_mongo_sources(settings)
    recomputed_df, recomputed_metrics = integrate_sources(
        pais_envejecimiento_df,
        pais_poblacion_df,
        costos_df,
        big_mac_df,
        logger,
    )
    report["recomputed_integration"] = {
        "rows_integrated": int(len(recomputed_df)),
        "transform_metrics": recomputed_metrics,
    }

    total_unmatched = sum(
        len(items) for items in recomputed_metrics.get("unmatched", {}).values()
    )
    max_allowed_unmatched = max(1, int(len(recomputed_df) * 0.05))

    if len(recomputed_df) != dw.get("stg_count"):
        failures.append("La integracion recomputada no coincide con el conteo de staging.")
    if total_unmatched > max_allowed_unmatched:
        failures.append(
            f"Se detectaron demasiados huerfanos por pais: {total_unmatched} > {max_allowed_unmatched}."
        )
    if len(recomputed_df) != source.get("pais_poblacion_rows"):
        failures.append("El total integrado no coincide con el total de paises en pais_poblacion.")
    if mongo_cost_total != len(recomputed_df):
        failures.append("El total de documentos turistico en Mongo no coincide con los paises integrados.")
    if mongo_counts.get("paises_mundo_big_mac", 0) != len(recomputed_df):
        failures.append("El total de documentos Big Mac no coincide con los paises integrados.")

    report["status"] = "passed" if not failures else "failed"
    report["failures"] = failures
    output = json.dumps(report, indent=2, default=str)
    print(output)

    report_path = settings.log_dir / "verification_report.json"
    report_path.write_text(output, encoding="utf-8")
    logger.info("Reporte de verificacion escrito en %s", report_path)

    if failures:
        sys.exit(1)


if __name__ == "__main__":
    main()
