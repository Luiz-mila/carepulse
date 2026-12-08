FROM apache/airflow:3.4.0

# The project's own packages (dbt, psycopg, requests...) live in a separate
# virtualenv, so they can never clash with the packages Airflow pins.
COPY requirements.txt /tmp/requirements.txt
RUN python -m venv /opt/airflow/carepulse-venv \
    && /opt/airflow/carepulse-venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt

# Folder where download_nhs_ae.py saves the CSV (created before the COPY so the airflow user owns it).
RUN mkdir -p /opt/airflow/carepulse/data/raw
COPY --chown=airflow:0 ingestion /opt/airflow/carepulse/ingestion
COPY --chown=airflow:0 dbt /opt/airflow/carepulse/dbt
COPY --chown=airflow:0 airflow/dags /opt/airflow/dags
