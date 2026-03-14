from __future__ import annotations

import pandas as pd

from src.config import Settings
from src.db.mongo import get_mongo_client


def extract_mongo_sources(settings: Settings) -> tuple[pd.DataFrame, pd.DataFrame]:
    client = get_mongo_client(settings)
    try:
        database = client[settings.mongo_db]
        collection_names = set(database.list_collection_names())
        costos_collections = sorted(
            name for name in collection_names if name.startswith("costos_turisticos_")
        )
        if not costos_collections:
            raise ValueError(
                "No se encontraron colecciones costos_turisticos_* en MongoDB Atlas."
            )
        if "paises_mundo_big_mac" not in collection_names:
            raise ValueError("No se encontro la coleccion paises_mundo_big_mac en MongoDB Atlas.")

        costos_records: list[dict] = []
        for collection_name in costos_collections:
            for document in database[collection_name].find({}, {"_id": 0}):
                document["source_collection"] = collection_name
                costos_records.append(document)

        big_mac_records = list(
            database["paises_mundo_big_mac"].find({}, {"_id": 0})
        )
        return pd.DataFrame(costos_records), pd.DataFrame(big_mac_records)
    finally:
        client.close()
