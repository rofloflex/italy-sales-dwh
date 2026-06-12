# Data Model

## Источники данных

В тестовом задании используются Excel-источники:

* факт продаж за февраль 2025;
* факт продаж за февраль 2026;
* план продаж за февраль 2026.

Факты продаж за 2025 и 2026 имеют одинаковую структуру и загружаются в единую sales model.

План хранится отдельно, так как имеет другое зерно данных.

---

# Общая схема модели

```text
stg.sales_raw
stg.plan_raw
stg.data_quality_issues
    ↓
transform.sales
transform.plan
    ↓
dwh.dim_date
dwh.dim_menu_item
dwh.dim_order_type
dwh.fact_sales
dwh.fact_plan
    ↓
mart.daily_sales
mart.plan_vs_fact_daily
mart.sales_by_order_type
```

---

# STAGING

STAGING — слой сырых данных из Excel.

На этом слое данные сохраняются в текстовом виде с минимальной обработкой.

---

## stg.sales_raw

Таблица содержит сырые строки факта продаж за 2025 и 2026 год.

### Поля

* `accounting_day_raw`
* `check_number_raw`
* `open_time_raw`
* `open_hour_raw`
* `close_time_raw`
* `close_hour_raw`
* `menu_item_raw`
* `category_raw`
* `order_type_raw`
* `quantity_raw`
* `guest_count_raw`
* `amount_discounted_raw`
* `source_sheet`
* `loaded_at`

---

## stg.plan_raw

Таблица содержит сырые строки плана продаж за февраль 2026.

### Поля

* `accounting_day_raw`
* `plan_total_raw`
* `plan_restaurant_raw`
* `plan_banquet_own_raw`
* `plan_banquet_cb_raw`
* `plan_aggregator_raw`
* `plan_pickup_raw`
* `plan_delivery_raw`
* `avg_check_restaurant_raw`
* `avg_check_delivery_raw`
* `avg_guest_check_restaurant_raw`
* `avg_guest_check_delivery_raw`
* `avg_guest_check_banquet_raw`
* `source_sheet`
* `loaded_at`

### Особенности загрузки

* Excel-лист читается с `header=1`;
* пустые `Unnamed`-колонки удаляются при загрузке;
* строка `Итого` исключается из загрузки.

---

## stg.data_quality_issues

Таблица для сохранения результатов базовых data quality checks.

### Поля

* `issue_id`
* `source_table`
* `source_sheet`
* `issue_type`
* `issue_description`
* `source_key`
* `raw_payload`
* `created_at`

---

# TRANSFORM

TRANSFORM — слой очистки и приведения типов.

---

## transform.sales

Таблица содержит очищенные и типизированные строки факта продаж.

### Поля

* `accounting_date`
* `check_number`
* `open_datetime`
* `open_hour`
* `close_datetime`
* `close_hour`
* `menu_item_name`
* `category_name`
* `order_type_name`
* `order_channel`
* `quantity`
* `guest_count`
* `amount_discounted`
* `source_year`
* `source_sheet`
* `loaded_at`

### Выполняемые преобразования

* преобразование даты в `DATE`;
* преобразование времени открытия и закрытия в `TIMESTAMP`;
* очистка строк через `TRIM` и `NULLIF`;
* приведение числовых полей;
* определение `source_year`;
* нормализация `order_type`.

### Нормализация order_channel

| Исходное значение            | order_channel |
| ---------------------------- | ------------- |
| банкет                       | banquet       |
| агрегатор / яндекс           | aggregator    |
| самовывоз / с собой          | pickup        |
| доставка / сайт / приложение | delivery      |
| веранда / ресторан           | restaurant    |
| остальные значения           | other         |

---

## transform.plan

Таблица содержит очищенные и типизированные строки плана продаж.

### Поля

* `accounting_date`
* `plan_total_amount`
* `plan_restaurant_amount`
* `plan_banquet_own_amount`
* `plan_banquet_cb_amount`
* `plan_aggregator_amount`
* `plan_pickup_amount`
* `plan_delivery_amount`
* `avg_check_restaurant`
* `avg_check_delivery`
* `avg_guest_check_restaurant`
* `avg_guest_check_delivery`
* `avg_guest_check_banquet`
* `loaded_at`

### Выполняемые преобразования

* преобразование даты плана;
* приведение сумм к `NUMERIC`;
* приведение средних чеков к `NUMERIC`.

---

# DWH

DWH — слой факт-таблиц и измерений.

---

# Зерно данных

## dwh.fact_sales

Одна строка соответствует одной позиции внутри чека.

Один чек может содержать несколько строк.

Для идентификации чека используется составной ключ:

```text
date_id + check_number
```

---

## dwh.fact_plan

Одна строка соответствует одному дню плана.

---

# Dimension Tables

## dwh.dim_date

Измерение дат.

### Поля

* `date_id`
* `date_value`
* `year_num`
* `month_num`
* `day_num`
* `weekday_num`
* `is_weekend`

---

## dwh.dim_menu_item

Измерение блюд и позиций меню.

### Поля

* `menu_item_id`
* `menu_item_name`
* `category_name`
* `is_modifier`

---

## dwh.dim_order_type

Измерение типов заказов.

### Поля

* `order_type_id`
* `order_type_name`
* `order_channel`

---

# Fact Tables

## dwh.fact_sales

Основная факт-таблица продаж.

### Поля

* `sale_id`
* `date_id`
* `menu_item_id`
* `order_type_id`
* `check_number`
* `open_datetime`
* `close_datetime`
* `open_hour`
* `close_hour`
* `quantity`
* `guest_count`
* `amount_discounted`
* `source_year`
* `loaded_at`

### Особенности загрузки

Факт продаж загружается из `transform.sales` через JOIN с:

* `dwh.dim_date`
* `dwh.dim_menu_item`
* `dwh.dim_order_type`

Текущая реализация предполагает, что необходимые dimension records уже существуют к моменту загрузки фактов.

---

## dwh.fact_plan

Факт-таблица плана продаж.

### Поля

* `plan_id`
* `date_id`
* `plan_total_amount`
* `plan_restaurant_amount`
* `plan_banquet_own_amount`
* `plan_banquet_cb_amount`
* `plan_aggregator_amount`
* `plan_pickup_amount`
* `plan_delivery_amount`
* `avg_check_restaurant`
* `avg_check_delivery`
* `avg_guest_check_restaurant`
* `avg_guest_check_delivery`
* `avg_guest_check_banquet`
* `loaded_at`

---

# DATA MARTS

Mart layer реализован через PostgreSQL views.

---

## mart.daily_sales

Витрина продаж по дням.

### Поля

* `accounting_date`
* `revenue`
* `checks_count`
* `guests_count`
* `avg_check`
* `avg_guest_check`

### Логика расчета

1. данные агрегируются до уровня чека;
2. выручка считается как `SUM(amount_discounted)`;
3. гости считаются как `MAX(guest_count)` внутри чека;
4. затем выполняется агрегация до уровня дня.

---

## mart.plan_vs_fact_daily

Витрина план-факт по дням.

### Поля

* `accounting_date`
* `plan_total_amount`
* `fact_total_amount`
* `delta_amount`
* `plan_completion_pct`

### Логика расчета

* `plan_total_amount` берется из `dwh.fact_plan`;
* `fact_total_amount` берется из `mart.daily_sales.revenue`;
* `delta_amount = fact_total_amount - plan_total_amount`;
* `plan_completion_pct = fact_total_amount / plan_total_amount * 100`.

---

## mart.sales_by_order_type

Витрина продаж по каналам заказов.

### Поля

* `accounting_date`
* `order_channel`
* `revenue`
* `checks_count`
* `guests_count`

### Логика расчета

1. данные агрегируются до уровня:

   * `accounting_date`
   * `order_channel`
   * `check_number`
2. выручка считается как `SUM(amount_discounted)`;
3. гости считаются как `MAX(guest_count)` внутри чека;
4. затем выполняется итоговая агрегация.

---

# Правила расчета метрик

## Выручка

```sql
SUM(amount_discounted)
```

---

## Количество гостей

Так как `guest_count` повторяется внутри строк одного чека, используется логика:

```sql
MAX(guest_count)
```

на уровне чека.

---

## Average check

```sql
SUM(check_revenue) / NULLIF(COUNT(*), 0)
```

---

## Average guest check

```sql
SUM(check_revenue) / NULLIF(SUM(check_guests), 0)
```

---

# Стратегия загрузки

Текущая реализация использует full reload strategy.

При каждом запуске pipeline пересоздаются:

* `transform.sales`
* `transform.plan`
* `dwh.dim_date`
* `dwh.dim_menu_item`
* `dwh.dim_order_type`
* `dwh.fact_sales`
* `dwh.fact_plan`

Mart layer создается через `CREATE OR REPLACE VIEW`.

---

# Особенности и ограничения модели

1. `guest_count` хранится на уровне чека, но повторяется внутри строк позиций.
2. Нулевые суммы не удаляются автоматически.
3. Отрицательные суммы сохраняются в pipeline и логируются в `stg.data_quality_issues`.
4. Неизвестные типы заказов попадают в `order_channel = 'other'`.
5. Загрузка фактов использует INNER JOIN с dimension tables.
6. Reconciliation между слоями в текущей реализации не автоматизирован.
7. Incremental loading и CDC не реализованы.
