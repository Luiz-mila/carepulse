FROM postgres:18
COPY init.sql /docker-entrypoint-initdb.d/01_init.sql
COPY grafana_user.sql /docker-entrypoint-initdb.d/02_grafana_user.sql
COPY raw_tables.sql /docker-entrypoint-initdb.d/03_raw_tables.sql
COPY freshness.sql /docker-entrypoint-initdb.d/04_freshness.sql
COPY airflow_db.sql /docker-entrypoint-initdb.d/05_airflow_db.sql
