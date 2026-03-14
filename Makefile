SHELL := /bin/bash
DOCKER_COMPOSE := docker compose

.PHONY: up down bootstrap seed-sql seed-mongo run-python-etl run-airflow-etl verify logs ps

up:
	$(DOCKER_COMPOSE) up -d --build postgres airflow-init airflow-webserver airflow-scheduler

down:
	$(DOCKER_COMPOSE) down

bootstrap:
	bash scripts/bootstrap_all.sh

seed-sql:
	$(DOCKER_COMPOSE) exec -T airflow-webserver python scripts/seed_relational.py

seed-mongo:
	$(DOCKER_COMPOSE) exec -T airflow-webserver python scripts/seed_mongo_atlas.py

run-python-etl:
	$(DOCKER_COMPOSE) exec -T airflow-webserver python scripts/run_python_etl.py

run-airflow-etl:
	$(DOCKER_COMPOSE) exec -T airflow-webserver airflow dags unpause lab_turismo_etl || true
	$(DOCKER_COMPOSE) exec -T airflow-webserver airflow dags trigger lab_turismo_etl

verify:
	$(DOCKER_COMPOSE) exec -T airflow-webserver python scripts/verify_pipeline.py

logs:
	$(DOCKER_COMPOSE) logs -f postgres airflow-webserver airflow-scheduler

ps:
	$(DOCKER_COMPOSE) ps
