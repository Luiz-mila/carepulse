# CarePulse

**An observable healthcare data platform on Linux.**

[![CI](https://github.com/Luiz-mila/carepulse/actions/workflows/ci.yml/badge.svg)](https://github.com/Luiz-mila/carepulse/actions/workflows/ci.yml)

CarePulse loads two real public datasets about the English health system (NHS A&E waiting times and UKHSA COVID-19 testing), turns them into a tested star schema with dbt, orchestrates the whole flow with Airflow and shows the result in Grafana, next to the health of the Linux machine that runs it. Everything is free, open source and runs on a laptop.

"Observable" has two meanings here: the **machine** is monitored (CPU, memory, disk, network) and so is the **data** (freshness per source, alert rules, tests at every layer).

## Architecture

```mermaid
flowchart LR
    NHS["NHS England<br/>monthly A&E CSV"]
    UKHSA["UKHSA Data Dashboard API<br/>daily PCR tests"]
    SYS["Linux collector<br/>psutil + systemd"]

    subgraph docker["Docker Compose"]
        AF["Airflow<br/>daily at 07:00 UTC"]
        RAW[("PostgreSQL<br/>raw")]
        DBT["dbt<br/>staging, marts, tests"]
        MARTS[("PostgreSQL<br/>analytics_marts")]
        OPS[("PostgreSQL<br/>ops")]
        GF["Grafana<br/>dashboards and alerts"]
    end

    NHS --> AF
    UKHSA --> AF
    AF -->|load| RAW
    AF -->|dbt build| DBT
    RAW --> DBT
    DBT --> MARTS
    MARTS --> GF
    SYS --> OPS
    OPS --> GF
```

## What you get

- **A daily pipeline** (Airflow): download the NHS file, load NHS and UKHSA data, then run `dbt build`. If a load fails, dbt does not run on incomplete data, and failed tasks retry automatically.
- **A tested star schema** (dbt): `dim_provider`, `fct_ae_monthly` and `fct_covid_pcr_daily`, built from staging views over the raw tables.
- **Two Grafana dashboards**: *System Health* (CPU, memory, disk, network, collection gaps) and *Healthcare Data* (share of A&E attendances seen within 4 hours, the 10 lowest-performing providers, COVID-19 PCR tests per day, and a data freshness table).
- **Alert rules** for stale data, with a different limit for each source.
- **CI** on every push: lint, unit tests and a full `dbt build` on a temporary PostgreSQL.

## Tech stack

| Layer | Tools |
|---|---|
| Orchestration | Apache Airflow 3 (LocalExecutor) |
| Storage | PostgreSQL 18 |
| Transformation and tests | dbt-core 1.12 with dbt-postgres |
| Dashboards and alerts | Grafana 13 (provisioned from files) |
| Ingestion and collector | Python 3.14, requests, psycopg 3, psutil |
| Quality | pytest, ruff, GitHub Actions |
| Runtime | Docker Compose, systemd (collector) |

## Data sources

- **NHS England**: *A&E Attendances and Emergency Admissions*, a monthly CSV with one row per provider.
- **UKHSA Data Dashboard API**: daily COVID-19 PCR tests for England.
- **The machine itself**: CPU, memory, disk, network and process count, sampled with `psutil`.

Please check the terms of use of NHS England and UKHSA before reusing their data.

## Quick start

Requirements: Git and Docker with Compose v2. Developed and tested on Ubuntu 26.04 under WSL2 with Docker Desktop.

```bash
git clone https://github.com/Luiz-mila/carepulse.git
cd carepulse
cp .env.example .env
```

Edit `.env`: choose the passwords, and set `NHS_AE_URL` to the CSV link of the latest month on the [NHS England A&E statistics page](https://www.england.nhs.uk/statistics/statistical-work-areas/ae-waiting-times-and-activity/). Then start the stack:

```bash
docker compose up -d --build --wait
```

The first start takes a couple of minutes while Airflow initialises. Then:

1. Open Airflow at <http://localhost:8090>, unpause the `carepulse_pipeline` DAG and trigger it. Four green tasks mean the data is loaded and tested.
2. Open Grafana at <http://localhost:3000> (user `admin`, password `GRAFANA_PASSWORD` from `.env`) and look in the **CarePulse** folder.

All ports are bound to `127.0.0.1`, so nothing is exposed to your network.

### Optional: system metrics collector

The *System Health* dashboard needs the collector, which samples the machine every few seconds.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

sed -e "s|__USER__|$USER|" -e "s|__PROJECT_DIR__|$PWD|" \
    systemd/carepulse-collector.service \
    | sudo tee /etc/systemd/system/carepulse-collector.service
sudo systemctl daemon-reload
sudo systemctl enable --now carepulse-collector
```

### Development

```bash
pip install -r requirements-dev.txt
ruff check . && ruff format --check .
pytest -q
cd dbt && dbt build      # needs the database from docker compose
```

## Project layout

```
airflow/      Dockerfile and the pipeline DAG
ci/           fake data used by the CI
collector/    system metrics collector and a live terminal monitor
dbt/          dbt project: staging views, marts tables, tests
grafana/      provisioned dashboards, data source and alert rules
ingestion/    NHS and UKHSA download and load scripts
scripts/      first environment check
sql/          database init scripts: schemas, tables, roles, freshness view
systemd/      unit file for the collector
tests/        pytest unit tests
```

## Design decisions

- **Idempotent loads.** Every load is an upsert on the natural key, so re-running a task never duplicates data.
- **Raw, staging, marts.** Raw tables keep the data as delivered, staging views clean and rename it, and the marts are a small star schema materialised as tables.
- **Tests at every layer.** dbt tests (unique, not null, relationships and one singular test on the grain of the fact table), pytest unit tests for the Python code, and a CI that rebuilds everything on a clean database.
- **Least privilege.** Grafana connects as `grafana_reader`, which can only read `ops` and `analytics_marts`, never the raw or staging schemas. dbt re-applies the grants on every run.
- **Provisional data is hidden.** The UKHSA flag for late reporting was `false` for every row loaded, yet the newest days are revised upwards later (one day went from 21,944 to 38,667 tests). The staging model therefore treats the last 7 days of each metric as provisional, and the dashboards leave them out.
- **Freshness has two clocks.** The age of the newest data and the time of the last load are different things, and each source has its own limit: 14 days for UKHSA, 45 days for NHS, 1 hour for the collector.
- **Everything as code.** Dashboards, the data source and the alert rules are provisioned from files in the repository.
- **Configuration through environment variables.** No secret is stored in Git.
- **A small footprint.** The whole stack fits in a 4.8 GiB WSL2 virtual machine, with Airflow capped at 2 GiB.

## Known limitations

- **The NHS file link changes every month.** The URL contains a random suffix, so `NHS_AE_URL` must be updated by hand after each release. Scraping the page to find the link is not implemented.
- **Built for a laptop, not for production.** Airflow runs in `standalone` mode with `LocalExecutor`, without login, listening on localhost only. A production setup would need another executor, authentication and a secrets manager.
- **DAGs are baked into the Airflow image**, so changing a DAG means rebuilding the image.
- **One PostgreSQL server** holds the raw data, the marts, Airflow's metadata and the system metrics.
- **The pipeline depends on the machine being on.** With `catchup=False`, after downtime Airflow runs only the most recent missed schedule, and the collector leaves gaps in the metrics (visible in the dashboard).
- **A failed NHS download blocks dbt**, even when the UKHSA data loaded fine. This is deliberate: it avoids publishing half-updated marts.
- **Alert rules have no notification channel yet.** Their state is visible in Grafana only.
- **System metrics describe the Linux virtual machine**, not the Windows host, and WSL2 exposes no temperature sensor, so the temperature panel stays empty.
- **On Windows, Docker Desktop must start before the Ubuntu distribution**, otherwise the Docker socket is missing inside WSL.
- **UKHSA data lags by about 9 to 10 days**, and the NHS publishes monthly, so this is a monitoring example, not a real-time system.

## About the Author

**Luiz Milaré** 

Data Engineer | SQL · Python · Airflow · PostgreSQL · Docker · Snowflake · AWS · Power BI

📍 London, United Kingdom 📧 [milahercu@gmail.com](mailto:milahercu@gmail.com) 🔗 [GitHub](https://github.com/Luiz-mila) · [LinkedIn](https://www.linkedin.com/in/luiz-milar%C3%A9/)

Data Engineer and BI Analyst with hands-on experience building ETL pipelines, data warehouses, and analytical dashboards, including prior work on sensitive medical datasets for AI model fine-tuning. RNCP Level 6 certified in Data Engineering, with a BSc in Computer Science and a Snowflake SQL certification. Fluent in Portuguese, French, English, and Italian, working across international data environments with a focus on healthcare, finance, and e-commerce domains.
