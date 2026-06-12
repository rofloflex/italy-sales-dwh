-- =========================================================
-- STAGING TABLES
-- =========================================================

CREATE TABLE IF NOT EXISTS stg.sales_raw (
    accounting_day_raw      TEXT,
    check_number_raw        TEXT,
    open_time_raw           TEXT,
    open_hour_raw           TEXT,
    close_time_raw          TEXT,
    close_hour_raw          TEXT,
    menu_item_raw           TEXT,
    category_raw            TEXT,
    order_type_raw          TEXT,
    quantity_raw            TEXT,
    guest_count_raw         TEXT,
    amount_discounted_raw   TEXT,
    source_sheet            TEXT,
    loaded_at               TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS stg.plan_raw (
    accounting_day_raw      TEXT,
    plan_total_raw          TEXT,
    plan_restaurant_raw     TEXT,
    plan_banquet_own_raw    TEXT,
    plan_banquet_cb_raw     TEXT,
    plan_aggregator_raw     TEXT,
    plan_pickup_raw         TEXT,
    plan_delivery_raw       TEXT,
    avg_check_restaurant_raw TEXT,
    avg_check_delivery_raw   TEXT,
    avg_guest_check_restaurant_raw TEXT,
    avg_guest_check_delivery_raw   TEXT,
    avg_guest_check_banquet_raw    TEXT,
    source_sheet            TEXT,
    loaded_at               TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);



CREATE TABLE IF NOT EXISTS stg.data_quality_issues (
    issue_id           BIGSERIAL PRIMARY KEY,
    source_table       TEXT NOT NULL,
    source_sheet       TEXT,
    issue_type         TEXT NOT NULL,
    issue_description  TEXT NOT NULL,
    source_key         TEXT,
    raw_payload        JSONB,
    created_at         TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================================================
-- TRANSFORM TABLES
-- =========================================================

CREATE TABLE IF NOT EXISTS transform.sales (
    accounting_date     DATE,
    check_number        BIGINT,
    open_datetime       TIMESTAMP,
    open_hour           INT,
    close_datetime      TIMESTAMP,
    close_hour          INT,
    menu_item_name      TEXT,
    category_name       TEXT,
    order_type_name     TEXT,
    order_channel       TEXT,
    quantity            NUMERIC(18, 3),
    guest_count         INT,
    amount_discounted   NUMERIC(18, 2),
    source_year         INT,
    source_sheet        TEXT,
    loaded_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS transform.plan (
    accounting_date              DATE,
    plan_total_amount            NUMERIC(18, 2),
    plan_restaurant_amount       NUMERIC(18, 2),
    plan_banquet_own_amount      NUMERIC(18, 2),
    plan_banquet_cb_amount       NUMERIC(18, 2),
    plan_aggregator_amount       NUMERIC(18, 2),
    plan_pickup_amount           NUMERIC(18, 2),
    plan_delivery_amount         NUMERIC(18, 2),
    avg_check_restaurant         NUMERIC(18, 2),
    avg_check_delivery           NUMERIC(18, 2),
    avg_guest_check_restaurant   NUMERIC(18, 2),
    avg_guest_check_delivery     NUMERIC(18, 2),
    avg_guest_check_banquet      NUMERIC(18, 2),
    loaded_at                    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- =========================================================
-- DWH DIMENSIONS
-- =========================================================

CREATE TABLE IF NOT EXISTS dwh.dim_date (
    date_id      INT PRIMARY KEY,
    date_value   DATE NOT NULL UNIQUE,
    year_num     INT,
    month_num    INT,
    day_num      INT,
    weekday_num  INT,
    is_weekend   BOOLEAN
);

CREATE TABLE IF NOT EXISTS dwh.dim_menu_item (
    menu_item_id    BIGSERIAL PRIMARY KEY,
    menu_item_name  TEXT NOT NULL,
    category_name   TEXT,
    is_modifier     BOOLEAN DEFAULT FALSE,
    UNIQUE (menu_item_name, category_name)
);

CREATE TABLE IF NOT EXISTS dwh.dim_order_type (
    order_type_id    BIGSERIAL PRIMARY KEY,
    order_type_name  TEXT NOT NULL,
    order_channel    TEXT NOT NULL,
    UNIQUE (order_type_name, order_channel)
);


-- =========================================================
-- DWH FACTS
-- =========================================================

CREATE TABLE IF NOT EXISTS dwh.fact_sales (
    sale_id             BIGSERIAL PRIMARY KEY,
    date_id             INT REFERENCES dwh.dim_date(date_id),
    menu_item_id        BIGINT REFERENCES dwh.dim_menu_item(menu_item_id),
    order_type_id       BIGINT REFERENCES dwh.dim_order_type(order_type_id),

    check_number        BIGINT,
    open_datetime       TIMESTAMP,
    close_datetime      TIMESTAMP,
    open_hour           INT,
    close_hour          INT,

    quantity            NUMERIC(18, 3),
    guest_count         INT,
    amount_discounted   NUMERIC(18, 2),

    source_year         INT,
    loaded_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dwh.fact_plan (
    plan_id                     BIGSERIAL PRIMARY KEY,
    date_id                     INT REFERENCES dwh.dim_date(date_id),

    plan_total_amount           NUMERIC(18, 2),
    plan_restaurant_amount      NUMERIC(18, 2),
    plan_banquet_own_amount     NUMERIC(18, 2),
    plan_banquet_cb_amount      NUMERIC(18, 2),
    plan_aggregator_amount      NUMERIC(18, 2),
    plan_pickup_amount          NUMERIC(18, 2),
    plan_delivery_amount        NUMERIC(18, 2),

    avg_check_restaurant        NUMERIC(18, 2),
    avg_check_delivery          NUMERIC(18, 2),
    avg_guest_check_restaurant  NUMERIC(18, 2),
    avg_guest_check_delivery    NUMERIC(18, 2),
    avg_guest_check_banquet     NUMERIC(18, 2),

    loaded_at                   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);