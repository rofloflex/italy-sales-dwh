# Italy Sales DWH Pipeline

Mini DWH pipeline для тестового задания Data Engineer: загрузка Excel-источников, базовые data quality checks, ETL-трансформации и построение аналитических витрин в PostgreSQL.

Проект реализован с использованием:

* Python 3.10+
* PostgreSQL 14+
* Apache Airflow 2.10
* Pandas
* SQL
* Docker Compose
* Makefile

---

## Описание

Pipeline выполняет следующий поток обработки данных:

```text
Excel
→ STAGING
→ BASIC DATA QUALITY CHECKS
→ TRANSFORM
→ DWH
→ DATA MARTS
```

Airflow используется для orchestration ETL pipeline.

---

## Quick Start через Docker Compose

```bash
make setup-env
make build
make up
```

После запуска будут подняты:

* PostgreSQL на `localhost:5433`;
* база `italy_dwh`;
* Airflow на `http://localhost:8080`.

Airflow credentials:

```text
login: airflow
password: airflow
```

Запуск DAG:

```bash
make trigger
```

Просмотр логов:

```bash
make logs
```

PostgreSQL shell:

```bash
make db-shell
```



## Airflow DAG

Airflow orchestration и успешное выполнение ETL pipeline.

![Airflow Home](img/airflow_home.png)

---
Проверка mart views:
```sql
SELECT * FROM mart.daily_sales LIMIT 10;
SELECT * FROM mart.plan_vs_fact_daily LIMIT 10;
SELECT * FROM mart.sales_by_order_type LIMIT 10;
```

Остановка контейнеров:

```bash
make down
```

Полная очистка:

```bash
make clean
```

---

## Documentation

* `docs/project_structure.md`
* `docs/dwh_architecture.md`
* `docs/data_model.md`
* `docs/data_quality_notes.md`

---

## Архитектура DWH

Используемые слои:

* `stg` — сырые данные из Excel;
* `transform` — очистка и преобразование данных;
* `dwh` — факт-таблицы и dimension tables;
* `mart` — аналитические витрины.

---

## Airflow Pipeline

DAG orchestrates ETL process:

```text
create_schemas
    ↓
create_tables
    ↓
load_excel_to_staging
    ↓
run_data_quality_checks
    ↓
transform_data
    ↓
create_marts
```
### DAG Graph View

Graph View ETL pipeline в Apache Airflow.

![Airflow Graph](img/airflow_graph.png)

---

## ETL Scripts

### `scripts/run_sql_file.py`

Helper script для выполнения SQL-файлов из папки `sql/`.

---

### `scripts/load_excel_to_staging.py`

Загрузка Excel-файлов в staging layer PostgreSQL.

Загружает данные в:

* `stg.sales_raw`
* `stg.plan_raw`

---

### `scripts/transform_data.py`

Скрипт выполняет базовые ETL-трансформации и загрузку данных в:

* `transform`
* `dwh`

Основные задачи:

* приведение типов данных;
* нормализация дат;
* очистка числовых полей;
* нормализация `order_type`;
* загрузка dimension tables;
* загрузка fact tables.

Pipeline использует full reload strategy: данные в слоях `transform` и `dwh` полностью перезагружаются при каждом запуске pipeline.

---

## Data Quality

Проверки качества данных реализованы в:

```text
sql/04_data_quality_checks.sql
```

Результат сохраняется в таблицу:

```text
stg.data_quality_issues
```

Реализованы базовые проверки:

* пустые даты;
* некорректные номера чеков;
* некорректные числовые значения;
* отрицательные суммы;
* некорректные плановые значения.

Отрицательные и нулевые суммы не удаляются автоматически, так как часть таких строк может относиться к корректировкам, округлениям или техническим позициям.

---

## Data Marts

Реализованы витрины:

* `mart.daily_sales`
* `mart.plan_vs_fact_daily`
* `mart.sales_by_order_type`

Average check рассчитывается через предварительную агрегацию до уровня чека, чтобы избежать двойного учета `guest_count`.

### PostgreSQL Data Marts

Пример аналитической витрины `mart.plan_vs_fact_daily` в PostgreSQL.

![PostgreSQL Marts](img/postgres_marts.png)

---

## Environment Variables

Пример переменных окружения находится в `.env.example`.

Для локального запуска Python scripts:

```bash
DB_HOST=localhost
DB_PORT=5433
DB_NAME=italy_dwh
DB_USER=postgres
DB_PASSWORD=postgres
EXCEL_PATH=data/italy_test_task.xlsx
```

---

## Ручной запуск ETL

```bash
python scripts/run_sql_file.py sql/01_create_schemas.sql
python scripts/run_sql_file.py sql/02_create_tables.sql
python scripts/load_excel_to_staging.py
python scripts/run_sql_file.py sql/04_data_quality_checks.sql
python scripts/transform_data.py
python scripts/run_sql_file.py sql/03_create_marts.sql
```

---

## Ограничения текущей реализации

Проект реализован как тестовое DWH-решение и intentionally упрощен относительно production-систем.

Текущая реализация использует:

* full reload вместо incremental loading;
* базовые DQ checks;
* отсутствие CDC/change tracking;
* отсутствие автоматического reconciliation между слоями;
* упрощенный orchestration pipeline.

Для production-решения следующими шагами были бы incremental loading, monitoring, alerting, lineage и расширенные DQ checks.
