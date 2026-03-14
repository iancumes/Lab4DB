from __future__ import annotations

import argparse
import json

from src.config import get_settings
from src.pipeline import run_programming_etl


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Ejecuta el ETL completo del ejercicio 2 usando Python."
    )
    parser.add_argument(
        "--skip-seed-relational",
        action="store_true",
        help="No recargar las tablas fuente de PostgreSQL antes de integrar.",
    )
    parser.add_argument(
        "--seed-mongo",
        action="store_true",
        help="Cargar los JSON en MongoDB Atlas si la coleccion esta vacia.",
    )
    parser.add_argument(
        "--mongo-force-reload",
        action="store_true",
        help="Recargar por completo las colecciones de MongoDB Atlas.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    settings = get_settings()
    summary = run_programming_etl(
        settings=settings,
        prepare_relational=not args.skip_seed_relational,
        prepare_mongo_sources=args.seed_mongo,
        mongo_force_reload=args.mongo_force_reload,
    )
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
