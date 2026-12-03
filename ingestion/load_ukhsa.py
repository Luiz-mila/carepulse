"""Load a UKHSA Data Dashboard metric into PostgreSQL."""

from db import connect
from ukhsa_api import BASE_URL, METRIC_PATH, fetch_all

INSERT_SQL = """
    INSERT INTO raw.ukhsa_metric (
        metric, geography, stratum, sex, age,
        metric_date, metric_value, in_reporting_delay_period
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (metric, geography, stratum, sex, age, metric_date)
    DO UPDATE SET
        metric_value = EXCLUDED.metric_value,
        in_reporting_delay_period = EXCLUDED.in_reporting_delay_period,
        loaded_at = now()
"""


def build_records(rows):
    """Pick the fields we store from each row returned by the API."""
    return [
        (
            row["metric"],
            row["geography"],
            row["stratum"],
            row["sex"],
            row["age"],
            row["date"],
            row["metric_value"],
            row.get("in_reporting_delay_period", False),
        )
        for row in rows
    ]


def main():
    """Download the metric and save every row in one transaction."""
    rows = fetch_all(BASE_URL + METRIC_PATH, {"page_size": 365})
    records = build_records(rows)
    with connect() as connection:
        connection.cursor().executemany(INSERT_SQL, records)
    print(f"Loaded {len(records)} records for {rows[0]['metric']}")


if __name__ == "__main__":
    main()
