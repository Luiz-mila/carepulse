"""CarePulse pipeline: load the NHS and UKHSA data, then build and test the dbt models."""

from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PROJECT_DIR = "/opt/airflow/carepulse"
PYTHON = "/opt/airflow/carepulse-venv/bin/python"
DBT = "/opt/airflow/carepulse-venv/bin/dbt"

with DAG(
    dag_id="carepulse_pipeline",
    start_date=datetime(2026, 12, 1),
    schedule="0 7 * * *",
    catchup=False,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=2)},
    tags=["carepulse"],
):
    download_nhs_ae = BashOperator(
        task_id="download_nhs_ae",
        bash_command=f"cd {PROJECT_DIR} && {PYTHON} ingestion/download_nhs_ae.py",
    )

    load_nhs_ae = BashOperator(
        task_id="load_nhs_ae",
        bash_command=f"cd {PROJECT_DIR} && {PYTHON} ingestion/load_nhs_ae.py",
    )

    load_ukhsa = BashOperator(
        task_id="load_ukhsa",
        bash_command=f"cd {PROJECT_DIR} && {PYTHON} ingestion/load_ukhsa.py",
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=f"cd {PROJECT_DIR}/dbt && {DBT} build",
    )

    download_nhs_ae >> load_nhs_ae
    [load_nhs_ae, load_ukhsa] >> dbt_build
