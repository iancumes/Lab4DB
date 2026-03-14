#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from src.config import get_settings
from src.pipeline import get_logger, seed_mongo


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Carga los JSON fuente en MongoDB Atlas."
    )
    parser.add_argument(
        "--force-reload",
        action="store_true",
        help="Borra y vuelve a insertar todos los documentos.",
    )
    args = parser.parse_args()

    settings = get_settings()
    logger = get_logger(settings)
    result = seed_mongo(settings, force_reload=args.force_reload)
    logger.info("Carga Mongo completada: %s", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
