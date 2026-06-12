import os
from datetime import datetime
from pathlib import Path

from airflow import DAG
from airflow.operators.bash import BashOperator


PROJECT_DIR = Path(os.getenv("ITALY_DWH_PROJECT_DIR", Path(__file__).resolve().parents[1]))
PYTHON_BIN = os.getenv("ITALY_DWH_PYTHON_BIN", "python")


def project_command(command: str) -> str:
    return f"cd {PROJECT_DIR} && {command}"


with DAG(
    dag_id="italy_sales_dwh_pipeline",
    description="ETL pipeline for Italy restaurant sales DWH",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["italy", "dwh", "sales"],
) as dag:

    create_schemas = BashOperator(
        task_id="create_schemas",
        bash_command=project_command(
            f"{PYTHON_BIN} scripts/run_sql_file.py sql/01_create_schemas.sql"
        ),
    )

    create_tables = BashOperator(
        task_id="create_tables",
        bash_command=project_command(
            f"{PYTHON_BIN} scripts/run_sql_file.py sql/02_create_tables.sql"
        ),
    )

    load_excel_to_staging = BashOperator(
        task_id="load_excel_to_staging",
        bash_command=project_command(
            f"{PYTHON_BIN} scripts/load_excel_to_staging.py"
        ),
    )

    run_data_quality_checks = BashOperator(
        task_id="run_data_quality_checks",
        bash_command=project_command(
            f"{PYTHON_BIN} scripts/run_sql_file.py sql/04_data_quality_checks.sql"
        ),
    )

    transform_data = BashOperator(
        task_id="transform_data",
        bash_command=project_command(
            f"{PYTHON_BIN} scripts/transform_data.py"
        ),
    )

    create_marts = BashOperator(
        task_id="create_marts",
        bash_command=project_command(
            f"{PYTHON_BIN} scripts/run_sql_file.py sql/03_create_marts.sql"
        ),
    )

    create_schemas >> create_tables >> load_excel_to_staging >> run_data_quality_checks >> transform_data >> create_marts
