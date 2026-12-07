"""First DAG: proves the scheduler, the DAG processor and the executor work."""

from datetime import datetime

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

with DAG(
    dag_id="hello_carepulse",
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
):
    BashOperator(task_id="say_hello", bash_command="echo 'Hello from CarePulse'")
