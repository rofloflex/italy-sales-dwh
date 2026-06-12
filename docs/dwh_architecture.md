# DWH Architecture

## Общая схема

```text
Excel files
    ↓
STAGING
    ↓
BASIC DATA QUALITY CHECKS
    ↓
TRANSFORM
    ↓
DWH
    ↓
DATA MARTS
```

Airflow используется для orchestration ETL pipeline.

---

# STAGING

STAGING — слой сырых данных.

На этом этапе данные загружаются из Excel практически без изменений.

Таблицы:

* `stg.sales_raw`
* `stg.plan_raw`
* `stg.data_quality_issues`

---

# TRANSFORM

TRANSFORM — слой очистки и преобразования данных.

На этом этапе выполняются:

* приведение типов данных;
* преобразование дат;
* очистка числовых полей;
* нормализация `order_type`;
* удаление технических строк из плана;
* базовая очистка структуры Excel.

Таблицы:

* `transform.sales`
* `transform.plan`

---

# DWH

DWH — слой факт-таблиц и измерений.

Основное зерно факта продаж:

> одна строка = одна позиция внутри чека.

---

## Dimension Tables

* `dwh.dim_date`
* `dwh.dim_menu_item`
* `dwh.dim_order_type`

---

## Fact Tables

* `dwh.fact_sales`
* `dwh.fact_plan`

Fact tables загружаются из слоя `transform` через JOIN с dimension tables.

Текущая реализация предполагает, что все необходимые dimension records уже существуют к моменту загрузки фактов.

---

# DATA MARTS

Реализованные витрины:

* `mart.daily_sales`
* `mart.plan_vs_fact_daily`
* `mart.sales_by_order_type`

---

# Основные особенности данных

## Факт продаж

Факт продаж хранится на уровне позиции внутри чека.

Основные поля:

* accounting_date;
* check_number;
* menu_item_name;
* order_type_name;
* quantity;
* guest_count;
* amount_discounted.

---

## План продаж

План хранится в Excel и содержит дневные плановые показатели.

---

# Основные допущения

1. Номер чека уникален в рамках учетного дня.
2. Одна строка соответствует одной позиции внутри чека.
3. `guest_count` относится ко всему чеку и повторяется внутри строк чека.
4. Строки с нулевой суммой не удаляются автоматически.
5. Отрицательные суммы сохраняются в pipeline и логируются в stg.data_quality_issues.
6. Строка `Итого` исключается из загрузки плана.
7. Данные 2025 и 2026 загружаются в единый sales fact.

---

# Airflow DAG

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
