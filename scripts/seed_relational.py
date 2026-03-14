#!/usr/bin/env python3
from __future__ import annotations

import json

from src.config import get_settings
from src.pipeline import get_logger, initialize_postgres, seed_relational


def main() -> None:
    settings = get_settings()
    logger = get_logger(settings)
    initialize_postgres(settings)
    result = seed_relational(settings)
    logger.info("Carga relacional completada: %s", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
