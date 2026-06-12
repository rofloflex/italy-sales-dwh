import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv


PROJECT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_DIR / ".env")

DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "italy_dwh")

EXCEL_PATH = Path(
    os.getenv("EXCEL_PATH", PROJECT_DIR / "data" / "italy_test_task.xlsx")
)


def get_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )


def clean_raw_value(value):
    if pd.isna(value):
        return None
    return str(value)


def load_sales_sheet(sheet_name: str) -> pd.DataFrame:
    df = pd.read_excel(EXCEL_PATH, sheet_name=sheet_name)

    df = df.rename(columns={
        "Учетный день": "accounting_day_raw",
        "Номер чека": "check_number_raw",
        "Время открытия": "open_time_raw",
        "Час открытия": "open_hour_raw",
        "Время закрытия": "close_time_raw",
        "Час закрытия": "close_hour_raw",
        "Блюдо": "menu_item_raw",
        "Категория блюда": "category_raw",
        "Тип заказа": "order_type_raw",
        "Количество блюд": "quantity_raw",
        "Количество гостей": "guest_count_raw",
        "Сумма со скидкой, р.": "amount_discounted_raw",
    })

    df["source_sheet"] = sheet_name

    columns = [
        "accounting_day_raw",
        "check_number_raw",
        "open_time_raw",
        "open_hour_raw",
        "close_time_raw",
        "close_hour_raw",
        "menu_item_raw",
        "category_raw",
        "order_type_raw",
        "quantity_raw",
        "guest_count_raw",
        "amount_discounted_raw",
        "source_sheet",
    ]

    return df[columns]


def load_plan_sheet() -> pd.DataFrame:
    df = pd.read_excel(EXCEL_PATH, sheet_name="план 02 2026", header=1)

    df = df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed")]
    df = df[df["Учетный день"].astype(str).str.lower() != "итого"]

    df = df.rename(columns={
        "Учетный день": "accounting_day_raw",
        "План на день": "plan_total_raw",
        "Ресторан": "plan_restaurant_raw",
        "БАНКЕТ НАШ": "plan_banquet_own_raw",
        "Банкет C&B": "plan_banquet_cb_raw",
        "Агрегатор": "plan_aggregator_raw",
        "Самовывоз": "plan_pickup_raw",
        "Доставка": "plan_delivery_raw",
        "Ресторан.1": "avg_check_restaurant_raw",
        "Доставка.1": "avg_check_delivery_raw",
        "Ресторан.2": "avg_guest_check_restaurant_raw",
        "Доставка.2": "avg_guest_check_delivery_raw",
        "Банкет": "avg_guest_check_banquet_raw",
    })

    df["source_sheet"] = "план 02 2026"

    columns = [
        "accounting_day_raw",
        "plan_total_raw",
        "plan_restaurant_raw",
        "plan_banquet_own_raw",
        "plan_banquet_cb_raw",
        "plan_aggregator_raw",
        "plan_pickup_raw",
        "plan_delivery_raw",
        "avg_check_restaurant_raw",
        "avg_check_delivery_raw",
        "avg_guest_check_restaurant_raw",
        "avg_guest_check_delivery_raw",
        "avg_guest_check_banquet_raw",
        "source_sheet",
    ]

    return df[columns]


def insert_dataframe(conn, df: pd.DataFrame, schema: str, table: str, columns: list[str]):
    values = [
        tuple(clean_raw_value(row[col]) for col in columns)
        for _, row in df.iterrows()
    ]

    columns_sql = ", ".join(columns)

    query = f"""
        INSERT INTO {schema}.{table} ({columns_sql})
        VALUES %s
    """

    with conn.cursor() as cur:
        execute_values(cur, query, values, page_size=10000)


def main():
    sales_2025 = load_sales_sheet("факт 02 2025")
    sales_2026 = load_sales_sheet("факт 02 2026")
    sales_raw = pd.concat([sales_2025, sales_2026], ignore_index=True)

    plan_raw = load_plan_sheet()

    sales_columns = list(sales_raw.columns)
    plan_columns = list(plan_raw.columns)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE stg.sales_raw;")
            cur.execute("TRUNCATE TABLE stg.plan_raw;")

        insert_dataframe(conn, sales_raw, "stg", "sales_raw", sales_columns)
        insert_dataframe(conn, plan_raw, "stg", "plan_raw", plan_columns)

        conn.commit()

    print("Loaded to staging:")
    print(f"sales_raw rows: {len(sales_raw)}")
    print(f"plan_raw rows: {len(plan_raw)}")
    print(f"loaded_at: {datetime.now()}")


if __name__ == "__main__":
    main()