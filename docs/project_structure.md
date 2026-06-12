# Project Structure

## Общая структура проекта

```text
italy-data-engineer/
│
├── dags/
│   └── italy_sales_dwh_dag.py
│
├── data/
│   └── italy_test_task.xlsx
│
├── docker/
│   ├── airflow/
│   │   └── Dockerfile
│   └── postgres/
│       └── init.sql
│
├── docs/
│   ├── project_structure.md
│   ├── dwh_architecture.md
│   ├── data_model.md
│   └── data_quality_notes.md
│
├── img/
│   ├── airflow_home.png
│   ├── airflow_graph.png
│   └── postgres_schemas.png
│
├── scripts/
│   ├── load_excel_to_staging.py
│   ├── run_sql_file.py
│   └── transform_data.py
│
├── sql/
│   ├── 01_create_schemas.sql
│   ├── 02_create_tables.sql
│   ├── 03_create_marts.sql
│   └── 04_data_quality_checks.sql
│
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Makefile
├── fast_eda.ipynb
├── README.md
├── requirements.txt
└── requirements-airflow.txt
```

Runtime directories (`logs/`, `airflow_home/`, virtual environments, Docker volumes) не входят в repository и исключены через `.gitignore`.

---

# dags/

Airflow DAGs.

## `italy_sales_dwh_dag.py`

Main Airflow DAG для orchestration ETL pipeline.

Pipeline выполняет:

1. создание PostgreSQL schemas;
2. создание staging / transform / dwh tables;
3. загрузку Excel в staging;
4. запуск базовых data quality checks;
5. трансформацию данных и загрузку в DWH;
6. создание mart views.

---

# data/

Исходные данные проекта.

## `italy_test_task.xlsx`

Excel-файл с:

* фактом продаж за февраль 2025;
* фактом продаж за февраль 2026;
* планом продаж за февраль 2026.

---

# docker/

Локальная инфраструктура для запуска проекта через Docker Compose.

## `docker/airflow/Dockerfile`

Docker image для Airflow с Python dependencies проекта.

---

## `docker/postgres/init.sql`

Инициализация PostgreSQL:

* база `airflow`;
* база `italy_dwh`.

---

# docs/

Документация проекта.

## `project_structure.md`

Описание структуры проекта.

---

## `dwh_architecture.md`

Описание DWH architecture и data layers.

---

## `data_model.md`

Описание fact/dimension модели и mart views.

---

## `data_quality_notes.md`

Описание выявленных особенностей данных и реализованных DQ checks.

---

# img/

Скриншоты проекта.

## `airflow_home.png`

Airflow DAG list.

---

## `airflow_graph.png`

Graph View pipeline.

---

## `postgres_schemas.png`

Schemas в PostgreSQL.

---

# scripts/

Python ETL scripts.

---

## `load_excel_to_staging.py`

Загрузка Excel-данных в staging layer.

Основные задачи:

* чтение Excel;
* базовая подготовка DataFrame;
* загрузка данных в:

  * `stg.sales_raw`
  * `stg.plan_raw`

---

## `run_sql_file.py`

Helper script для выполнения SQL-файлов.

Используется для:

* DDL;
* DQ checks;
* создания mart views.

---

## `transform_data.py`

Скрипт выполняет базовые ETL-трансформации и загрузку данных в слои:

* `transform`
* `dwh`

Основные задачи:

* очистка данных;
* приведение типов;
* нормализация `order_type`;
* загрузка dimension tables;
* загрузка fact tables.

---

# sql/

SQL scripts.

---

## `01_create_schemas.sql`

Создание schemas:

* `stg`
* `transform`
* `dwh`
* `mart`

---

## `02_create_tables.sql`

Создание staging, transform, dimension и fact tables.

---

## `03_create_marts.sql`

Создание аналитических витрин:

* `mart.daily_sales`
* `mart.plan_vs_fact_daily`
* `mart.sales_by_order_type`

---

## `04_data_quality_checks.sql`

Базовые data quality checks.

Результат сохраняется в:

```text
stg.data_quality_issues
```

---

# docker-compose.yml

Локальный запуск инфраструктуры:

* PostgreSQL;
* Airflow webserver;
* Airflow scheduler.

---

# Makefile

Команды для локального запуска проекта:

* `make setup-env`
* `make build`
* `make up`
* `make trigger`
* `make logs`
* `make db-shell`
* `make down`
* `make clean`

---

# fast_eda.ipynb

Jupyter notebook для exploratory data analysis.

Содержит:

* анализ структуры Excel;
* анализ пропусков;
* проверку основных метрик;
* исследование особенностей данных.

---

# requirements.txt

Python dependencies для ETL scripts.

---

# requirements-airflow.txt

Python dependencies для локального запуска Airflow.
