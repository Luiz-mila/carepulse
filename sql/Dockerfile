FROM postgres:18
COPY init.sql /docker-entrypoint-initdb.d/01_init.sql
COPY grafana_user.sql /docker-entrypoint-initdb.d/02_grafana_user.sql