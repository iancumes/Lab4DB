#!/usr/bin/env bash
set -euo pipefail

psql -v ON_ERROR_STOP=1 --username "${POSTGRES_USER}" --dbname "${POSTGRES_DB}" <<-EOSQL
    SELECT 'CREATE DATABASE ${SRC_DB_NAME}'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${SRC_DB_NAME}')\gexec

    SELECT 'CREATE DATABASE ${DW_DB_NAME}'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${DW_DB_NAME}')\gexec

    SELECT 'CREATE DATABASE ${AIRFLOW_DB_NAME}'
    WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '${AIRFLOW_DB_NAME}')\gexec
EOSQL
