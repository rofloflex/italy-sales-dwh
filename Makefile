.PHONY: setup-env build up down restart logs ps trigger db-shell run-local clean

setup-env:
	@if [ ! -f .env ]; then cp .env.example .env; echo "Created .env from .env.example"; else echo ".env already exists"; fi

build:
	docker compose build

up:
	docker compose up -d

down:
	docker compose down

restart:
	docker compose down
	docker compose up -d

logs:
	docker compose logs -f airflow

ps:
	docker compose ps

trigger:
	docker compose exec airflow airflow dags trigger italy_sales_dwh_pipeline

db-shell:
	docker compose exec postgres psql -U postgres -d italy_dwh

run-local:
	python scripts/run_sql_file.py sql/01_create_schemas.sql
	python scripts/run_sql_file.py sql/02_create_tables.sql
	python scripts/load_excel_to_staging.py
	python scripts/run_sql_file.py sql/04_data_quality_checks.sql
	python scripts/transform_data.py
	python scripts/run_sql_file.py sql/03_create_marts.sql

clean:
	docker compose down -v
