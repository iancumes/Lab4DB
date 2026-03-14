from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from psycopg2 import sql as psycopg_sql
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
import numpy as np

from src.config import Settings


def create_engine_for_db(settings: Settings, database: str) -> Engine:
    return create_engine(
        settings.postgres_sqlalchemy_url(database),
        pool_pre_ping=True,
    )


def create_database_if_not_exists(settings: Settings, database: str) -> None:
    with psycopg2.connect(**settings.postgres_psycopg_kwargs(settings.postgres_admin_db)) as conn:
        conn.autocommit = True
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (database,),
            )
            exists = cursor.fetchone() is not None
            if not exists:
                cursor.execute(
                    psycopg_sql.SQL("CREATE DATABASE {}").format(
                        psycopg_sql.Identifier(database)
                    )
                )


def execute_sql_file(settings: Settings, database: str, sql_path: Path) -> None:
    sql_text = sql_path.read_text(encoding="utf-8")
    with psycopg2.connect(**settings.postgres_psycopg_kwargs(database)) as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql_text)
        conn.commit()


def fetch_dataframe(settings: Settings, database: str, query: str) -> pd.DataFrame:
    with psycopg2.connect(**settings.postgres_psycopg_kwargs(database)) as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            rows = cursor.fetchall()
            columns = [description[0] for description in cursor.description]
        return pd.DataFrame(rows, columns=columns)


def execute_statement(settings: Settings, database: str, statement: str, params: dict[str, Any] | None = None) -> None:
    engine = create_engine_for_db(settings, database)
    try:
        with engine.begin() as connection:
            connection.execute(text(statement), params or {})
    finally:
        engine.dispose()


def fetch_scalar(settings: Settings, database: str, query: str) -> Any:
    engine = create_engine_for_db(settings, database)
    try:
        with engine.connect() as connection:
            return connection.execute(text(query)).scalar()
    finally:
        engine.dispose()


def database_exists(settings: Settings, database: str) -> bool:
    with psycopg2.connect(**settings.postgres_psycopg_kwargs(settings.postgres_admin_db)) as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (database,))
            return cursor.fetchone() is not None


def table_exists(settings: Settings, database: str, schema: str, table_name: str) -> bool:
    query = """
    SELECT EXISTS (
        SELECT 1
        FROM information_schema.tables
        WHERE table_schema = :schema
          AND table_name = :table
    )
    """
    engine = create_engine_for_db(settings, database)
    try:
        with engine.connect() as connection:
            return bool(
                connection.execute(
                    text(query),
                    {"schema": schema, "table": table_name},
                ).scalar()
            )
    finally:
        engine.dispose()


def _normalize_record_value(value: Any) -> Any:
    if pd.isna(value):
        return None
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()
    return value


def bulk_insert_dataframe(
    settings: Settings,
    database: str,
    schema: str,
    table_name: str,
    dataframe: pd.DataFrame,
) -> int:
    if dataframe.empty:
        return 0

    columns = list(dataframe.columns)
    rows = [
        tuple(_normalize_record_value(value) for value in record)
        for record in dataframe.itertuples(index=False, name=None)
    ]

    insert_sql = psycopg_sql.SQL("INSERT INTO {}.{} ({}) VALUES %s").format(
        psycopg_sql.Identifier(schema),
        psycopg_sql.Identifier(table_name),
        psycopg_sql.SQL(", ").join(
            psycopg_sql.Identifier(column_name) for column_name in columns
        ),
    )

    with psycopg2.connect(**settings.postgres_psycopg_kwargs(database)) as conn:
        with conn.cursor() as cursor:
            execute_values(cursor, insert_sql.as_string(conn), rows, page_size=1000)
        conn.commit()
    return len(rows)
