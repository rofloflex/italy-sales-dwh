import os
import sys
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


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python scripts/run_sql_file.py sql/<file_name>.sql")

    sql_path = (PROJECT_DIR / sys.argv[1]).resolve()

    if not sql_path.exists():
        raise FileNotFoundError(f"SQL file not found: {sql_path}")

    if PROJECT_DIR not in sql_path.parents:
        raise ValueError("SQL file must be inside the project directory")

    sql = sql_path.read_text(encoding="utf-8")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()

    print(f"Executed SQL file: {sql_path.relative_to(PROJECT_DIR)}")


if __name__ == "__main__":
    main()
