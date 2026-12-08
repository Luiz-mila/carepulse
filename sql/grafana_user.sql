-- Read-only database user for Grafana
\getenv reader_password GRAFANA_DB_PASSWORD

CREATE ROLE grafana_reader LOGIN PASSWORD :'reader_password';
GRANT USAGE ON SCHEMA ops TO grafana_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA ops TO grafana_reader;
ALTER DEFAULT PRIVILEGES IN SCHEMA ops GRANT SELECT ON TABLES TO grafana_reader;

-- The dbt marts are created in this schema; the tables get their SELECT from dbt (+grants).
CREATE SCHEMA IF NOT EXISTS analytics_marts;
GRANT USAGE ON SCHEMA analytics_marts TO grafana_reader;
