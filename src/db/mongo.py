from __future__ import annotations

from pymongo import MongoClient

from src.config import Settings


def get_mongo_client(settings: Settings) -> MongoClient:
    return MongoClient(settings.require_mongo_uri(), serverSelectionTimeoutMS=10000)
