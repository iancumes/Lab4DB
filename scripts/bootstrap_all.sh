#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

if [[ ! -f ".env" ]]; then
  cp .env.example .env
  echo "Se creo .env desde .env.example. Complete al menos MONGO_URI y vuelva a ejecutar este script."
  exit 1
fi

get_env_value() {
  local key="$1"
  local value
  value="$(grep -E "^${key}=" .env | tail -n 1 | cut -d '=' -f 2- | tr -d '\r')"
  printf '%s' "${value}"
}

POSTGRES_USER_VALUE="$(get_env_value POSTGRES_USER)"
POSTGRES_ADMIN_DB_VALUE="$(get_env_value POSTGRES_ADMIN_DB)"
MONGO_URI_VALUE="$(get_env_value MONGO_URI)"

docker compose up -d --build postgres

echo "Esperando a PostgreSQL..."
until docker compose exec -T postgres pg_isready -U "${POSTGRES_USER_VALUE:-labuser}" -d "${POSTGRES_ADMIN_DB_VALUE:-postgres}" >/dev/null 2>&1; do
  sleep 3
done

docker compose up --build airflow-init
docker compose up -d airflow-webserver airflow-scheduler

echo "Esperando a Airflow..."
until docker compose exec -T airflow-webserver airflow db check >/dev/null 2>&1; do
  sleep 5
done

docker compose exec -T airflow-webserver python scripts/init_postgres.py
docker compose exec -T airflow-webserver python scripts/seed_relational.py

if [[ -z "${MONGO_URI_VALUE}" ]]; then
  echo "MONGO_URI esta vacio. PostgreSQL y Airflow quedaron listos, pero falta completar la credencial de Mongo Atlas."
  exit 1
fi

docker compose exec -T airflow-webserver python scripts/seed_mongo_atlas.py
docker compose exec -T airflow-webserver python scripts/run_python_etl.py --skip-seed-relational
docker compose exec -T airflow-webserver python scripts/verify_pipeline.py
docker compose exec -T airflow-webserver airflow dags unpause lab_turismo_etl || true

echo "Bootstrap completado."
