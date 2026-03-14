from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

import os

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - permite inspeccion local sin dependencias
    def load_dotenv(*args: Any, **kwargs: Any) -> bool:
        return False


def _parse_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass(slots=True)
class Settings:
    repo_root: Path
    data_dir: Path
    relational_data_dir: Path
    mongo_data_dir: Path
    sql_dir: Path
    log_dir: Path
    postgres_user: str
    postgres_password: str
    postgres_host: str
    postgres_port: int
    postgres_admin_db: str
    src_db_name: str
    dw_db_name: str
    airflow_db_name: str
    mongo_uri: str | None
    mongo_db: str
    mongo_force_reload: bool
    full_reload: bool
    log_level: str

    @classmethod
    def load(cls) -> "Settings":
        repo_root = Path(__file__).resolve().parents[1]
        load_dotenv(repo_root / ".env", override=False)
        settings = cls(
            repo_root=repo_root,
            data_dir=repo_root / "data",
            relational_data_dir=repo_root / "data" / "relational",
            mongo_data_dir=repo_root / "data" / "mongo",
            sql_dir=repo_root / "sql",
            log_dir=repo_root / "logs",
            postgres_user=os.getenv("POSTGRES_USER", "labuser"),
            postgres_password=os.getenv("POSTGRES_PASSWORD", "labpass123"),
            postgres_host=os.getenv("POSTGRES_HOST", "postgres"),
            postgres_port=int(os.getenv("POSTGRES_PORT", "5432")),
            postgres_admin_db=os.getenv("POSTGRES_ADMIN_DB", "postgres"),
            src_db_name=os.getenv("SRC_DB_NAME", "src_relacional"),
            dw_db_name=os.getenv("DW_DB_NAME", "dw_turismo"),
            airflow_db_name=os.getenv("AIRFLOW_DB_NAME", "airflow"),
            mongo_uri=os.getenv("MONGO_URI"),
            mongo_db=os.getenv("MONGO_DB", "lab_nosql_source"),
            mongo_force_reload=_parse_bool(os.getenv("MONGO_FORCE_RELOAD"), False),
            full_reload=_parse_bool(os.getenv("FULL_RELOAD"), True),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        )
        settings.ensure_directories()
        return settings

    def ensure_directories(self) -> None:
        for path in (
            self.data_dir,
            self.relational_data_dir,
            self.mongo_data_dir,
            self.log_dir,
        ):
            path.mkdir(parents=True, exist_ok=True)

    def postgres_sqlalchemy_url(self, database: str) -> str:
        user = quote_plus(self.postgres_user)
        password = quote_plus(self.postgres_password)
        host = self.postgres_host
        return (
            f"postgresql+psycopg2://{user}:{password}"
            f"@{host}:{self.postgres_port}/{database}"
        )

    def postgres_psycopg_kwargs(self, database: str) -> dict[str, Any]:
        return {
            "host": self.postgres_host,
            "port": self.postgres_port,
            "user": self.postgres_user,
            "password": self.postgres_password,
            "dbname": database,
        }

    def require_mongo_uri(self) -> str:
        if not self.mongo_uri:
            raise ValueError(
                "MONGO_URI no esta definido. Complete el archivo .env antes de usar MongoDB Atlas."
            )
        return self.mongo_uri

    @property
    def source_sql_path(self) -> Path:
        return self.sql_dir / "create_source.sql"

    @property
    def dw_sql_path(self) -> Path:
        return self.sql_dir / "create_dw.sql"

    @property
    def refresh_dw_sql_path(self) -> Path:
        return self.sql_dir / "refresh_dw.sql"


def get_settings() -> Settings:
    return Settings.load()
