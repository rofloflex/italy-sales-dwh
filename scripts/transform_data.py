import os
from datetime import datetime
from pathlib import Path

import psycopg2
from dotenv import load_dotenv


PROJECT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_DIR / ".env")

DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "italy_dwh")


def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )


def execute_sql(conn, sql: str):
    with conn.cursor() as cur:
        cur.execute(sql)


def main():
    with get_connection() as conn:
        execute_sql(conn, "TRUNCATE TABLE transform.sales;")
        execute_sql(conn, "TRUNCATE TABLE transform.plan;")

        execute_sql(conn, """
            INSERT INTO transform.sales (
                accounting_date,
                check_number,
                open_datetime,
                open_hour,
                close_datetime,
                close_hour,
                menu_item_name,
                category_name,
                order_type_name,
                order_channel,
                quantity,
                guest_count,
                amount_discounted,
                source_year,
                source_sheet
            )
            SELECT
                CASE WHEN accounting_day_raw ~ '^\\d{4}-\\d{2}-\\d{2}' THEN accounting_day_raw::date ELSE NULL END AS accounting_date,
                CASE WHEN TRIM(check_number_raw) ~ '^[-]?[0-9]+$' THEN check_number_raw::bigint ELSE NULL END AS check_number,
                CASE WHEN NULLIF(TRIM(open_time_raw), '') IS NOT NULL THEN open_time_raw::timestamp ELSE NULL END AS open_datetime,
                CASE WHEN TRIM(open_hour_raw) ~ '^[-]?[0-9]+$' THEN open_hour_raw::int ELSE NULL END AS open_hour,
                CASE WHEN NULLIF(TRIM(close_time_raw), '') IS NOT NULL THEN close_time_raw::timestamp ELSE NULL END AS close_datetime,
                CASE WHEN TRIM(close_hour_raw) ~ '^[-]?[0-9]+$' THEN close_hour_raw::int ELSE NULL END AS close_hour,
                NULLIF(TRIM(menu_item_raw), '') AS menu_item_name,
                NULLIF(TRIM(category_raw), '') AS category_name,
                NULLIF(TRIM(order_type_raw), '') AS order_type_name,
                CASE
                    WHEN LOWER(order_type_raw) LIKE '%банкет%' THEN 'banquet'
                    WHEN LOWER(order_type_raw) LIKE '%агрегатор%' THEN 'aggregator'
                    WHEN LOWER(order_type_raw) LIKE '%яндекс%' THEN 'aggregator'
                    WHEN LOWER(order_type_raw) LIKE '%самовывоз%' THEN 'pickup'
                    WHEN LOWER(order_type_raw) LIKE '%с собой%' THEN 'pickup'
                    WHEN LOWER(order_type_raw) LIKE '%доставка%' THEN 'delivery'
                    WHEN LOWER(order_type_raw) LIKE '%сайт%' THEN 'delivery'
                    WHEN LOWER(order_type_raw) LIKE '%приложение%' THEN 'delivery'
                    WHEN LOWER(order_type_raw) LIKE '%веранда%' THEN 'restaurant'
                    WHEN LOWER(order_type_raw) LIKE '%ресторан%' THEN 'restaurant'
                    ELSE 'other'
                END AS order_channel,
                CASE WHEN TRIM(quantity_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN quantity_raw::numeric ELSE NULL END AS quantity,
                CASE WHEN TRIM(guest_count_raw) ~ '^[-]?[0-9]+$' THEN guest_count_raw::int ELSE NULL END AS guest_count,
                CASE WHEN TRIM(amount_discounted_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN amount_discounted_raw::numeric ELSE NULL END AS amount_discounted,
                CASE
                    WHEN source_sheet LIKE '%2025%' THEN 2025
                    WHEN source_sheet LIKE '%2026%' THEN 2026
                    ELSE NULL
                END AS source_year,
                source_sheet
            FROM stg.sales_raw
            WHERE NULLIF(TRIM(accounting_day_raw), '') IS NOT NULL;
        """)

        execute_sql(conn, """
            INSERT INTO transform.plan (
                accounting_date,
                plan_total_amount,
                plan_restaurant_amount,
                plan_banquet_own_amount,
                plan_banquet_cb_amount,
                plan_aggregator_amount,
                plan_pickup_amount,
                plan_delivery_amount,
                avg_check_restaurant,
                avg_check_delivery,
                avg_guest_check_restaurant,
                avg_guest_check_delivery,
                avg_guest_check_banquet
            )
            SELECT
                CASE WHEN accounting_day_raw ~ '^\\d{4}-\\d{2}-\\d{2}' THEN accounting_day_raw::date ELSE NULL END AS accounting_date,
                CASE WHEN TRIM(plan_total_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN plan_total_raw::numeric ELSE NULL END,
                CASE WHEN TRIM(plan_restaurant_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN plan_restaurant_raw::numeric ELSE NULL END,
                CASE WHEN TRIM(plan_banquet_own_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN plan_banquet_own_raw::numeric ELSE NULL END,
                CASE WHEN TRIM(plan_banquet_cb_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN plan_banquet_cb_raw::numeric ELSE NULL END,
                CASE WHEN TRIM(plan_aggregator_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN plan_aggregator_raw::numeric ELSE NULL END,
                CASE WHEN TRIM(plan_pickup_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN plan_pickup_raw::numeric ELSE NULL END,
                CASE WHEN TRIM(plan_delivery_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN plan_delivery_raw::numeric ELSE NULL END,
                CASE WHEN TRIM(avg_check_restaurant_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN avg_check_restaurant_raw::numeric ELSE NULL END,
                CASE WHEN TRIM(avg_check_delivery_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN avg_check_delivery_raw::numeric ELSE NULL END,
                CASE WHEN TRIM(avg_guest_check_restaurant_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN avg_guest_check_restaurant_raw::numeric ELSE NULL END,
                CASE WHEN TRIM(avg_guest_check_delivery_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN avg_guest_check_delivery_raw::numeric ELSE NULL END,
                CASE WHEN TRIM(avg_guest_check_banquet_raw) ~ '^[-]?[0-9]+([.][0-9]+)?$' THEN avg_guest_check_banquet_raw::numeric ELSE NULL END
            FROM stg.plan_raw
            WHERE NULLIF(TRIM(accounting_day_raw), '') IS NOT NULL;
        """)

        execute_sql(conn, "TRUNCATE TABLE dwh.fact_sales RESTART IDENTITY CASCADE;")
        execute_sql(conn, "TRUNCATE TABLE dwh.fact_plan RESTART IDENTITY CASCADE;")
        execute_sql(conn, "TRUNCATE TABLE dwh.dim_menu_item RESTART IDENTITY CASCADE;")
        execute_sql(conn, "TRUNCATE TABLE dwh.dim_order_type RESTART IDENTITY CASCADE;")
        execute_sql(conn, "TRUNCATE TABLE dwh.dim_date CASCADE;")

        execute_sql(conn, """
            INSERT INTO dwh.dim_date (
                date_id,
                date_value,
                year_num,
                month_num,
                day_num,
                weekday_num,
                is_weekend
            )
            SELECT DISTINCT
                TO_CHAR(accounting_date, 'YYYYMMDD')::int AS date_id,
                accounting_date AS date_value,
                EXTRACT(YEAR FROM accounting_date)::int AS year_num,
                EXTRACT(MONTH FROM accounting_date)::int AS month_num,
                EXTRACT(DAY FROM accounting_date)::int AS day_num,
                EXTRACT(ISODOW FROM accounting_date)::int AS weekday_num,
                CASE WHEN EXTRACT(ISODOW FROM accounting_date)::int IN (6, 7)
                    THEN TRUE ELSE FALSE
                END AS is_weekend
            FROM (
                SELECT accounting_date FROM transform.sales
                UNION
                SELECT accounting_date FROM transform.plan
            ) d
            WHERE accounting_date IS NOT NULL;
        """)

        execute_sql(conn, """
            INSERT INTO dwh.dim_menu_item (
                menu_item_name,
                category_name,
                is_modifier
            )
            SELECT DISTINCT
                menu_item_name,
                category_name,
                CASE
                    WHEN LOWER(category_name) LIKE '%модификатор%' THEN TRUE
                    ELSE FALSE
                END AS is_modifier
            FROM transform.sales
            WHERE menu_item_name IS NOT NULL;
        """)

        execute_sql(conn, """
            INSERT INTO dwh.dim_order_type (
                order_type_name,
                order_channel
            )
            SELECT DISTINCT
                order_type_name,
                order_channel
            FROM transform.sales
            WHERE order_type_name IS NOT NULL;
        """)

        execute_sql(conn, """
            INSERT INTO dwh.fact_sales (
                date_id,
                menu_item_id,
                order_type_id,
                check_number,
                open_datetime,
                close_datetime,
                open_hour,
                close_hour,
                quantity,
                guest_count,
                amount_discounted,
                source_year
            )
            SELECT
                dd.date_id,
                dmi.menu_item_id,
                dot.order_type_id,
                ts.check_number,
                ts.open_datetime,
                ts.close_datetime,
                ts.open_hour,
                ts.close_hour,
                ts.quantity,
                ts.guest_count,
                ts.amount_discounted,
                ts.source_year
            FROM transform.sales ts
            JOIN dwh.dim_date dd
                ON ts.accounting_date = dd.date_value
            JOIN dwh.dim_menu_item dmi
                ON ts.menu_item_name = dmi.menu_item_name
               AND COALESCE(ts.category_name, '') = COALESCE(dmi.category_name, '')
            JOIN dwh.dim_order_type dot
                ON ts.order_type_name = dot.order_type_name
               AND ts.order_channel = dot.order_channel;
        """)

        execute_sql(conn, """
            INSERT INTO dwh.fact_plan (
                date_id,
                plan_total_amount,
                plan_restaurant_amount,
                plan_banquet_own_amount,
                plan_banquet_cb_amount,
                plan_aggregator_amount,
                plan_pickup_amount,
                plan_delivery_amount,
                avg_check_restaurant,
                avg_check_delivery,
                avg_guest_check_restaurant,
                avg_guest_check_delivery,
                avg_guest_check_banquet
            )
            SELECT
                dd.date_id,
                tp.plan_total_amount,
                tp.plan_restaurant_amount,
                tp.plan_banquet_own_amount,
                tp.plan_banquet_cb_amount,
                tp.plan_aggregator_amount,
                tp.plan_pickup_amount,
                tp.plan_delivery_amount,
                tp.avg_check_restaurant,
                tp.avg_check_delivery,
                tp.avg_guest_check_restaurant,
                tp.avg_guest_check_delivery,
                tp.avg_guest_check_banquet
            FROM transform.plan tp
            JOIN dwh.dim_date dd
                ON tp.accounting_date = dd.date_value;
        """)

        conn.commit()

    print("Transform and DWH load completed")
    print(f"loaded_at: {datetime.now()}")


if __name__ == "__main__":
    main()