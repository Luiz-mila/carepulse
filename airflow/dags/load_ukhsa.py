"""Load the UKHSA COVID-19 PCR test counts into PostgreSQL."""

from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PROJECT_DIR = "/opt/airflow/carepulse"
PYTHON = "/opt/airflow/carepulse-venv/bin/python"

with DAG(
    dag_id="load_ukhsa",
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=2)},
    tags=["carepulse"],
):
    BashOperator(
        task_id="load_ukhsa_pcr_tests",
        bash_command=f"cd {PROJECT_DIR} && {PYTHON} ingestion/load_ukhsa.py",
    )
