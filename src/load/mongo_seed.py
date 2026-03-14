from __future__ import annotations

from pathlib import Path
import json

from src.config import Settings
from src.db.mongo import get_mongo_client


def _load_json_records(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as file_obj:
        records = json.load(file_obj)
    if not isinstance(records, list):
        raise ValueError(f"Se esperaba una lista de documentos en {path.name}.")
    return records


def seed_mongo_sources(
    settings: Settings,
    mongo_paths: dict[str, Path],
    force_reload: bool | None = None,
) -> dict[str, int]:
    should_force_reload = settings.mongo_force_reload if force_reload is None else force_reload
    client = get_mongo_client(settings)
    counts: dict[str, int] = {}
    try:
        database = client[settings.mongo_db]
        for filename, json_path in mongo_paths.items():
            collection_name = json_path.stem
            collection = database[collection_name]
            existing_documents = collection.count_documents({})
            if should_force_reload:
                collection.delete_many({})
                existing_documents = 0
            if existing_documents == 0:
                records = _load_json_records(json_path)
                cleaned_records = []
                for record in records:
                    record.pop("_id", None)
                    cleaned_records.append(record)
                if cleaned_records:
                    collection.insert_many(cleaned_records, ordered=False)
            counts[collection_name] = int(collection.count_documents({}))
        return counts
    finally:
        client.close()
