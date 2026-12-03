"""Download a metric from the UKHSA Data Dashboard API and print a summary."""

import requests

BASE_URL = "https://api.ukhsa-dashboard.data.gov.uk"
METRIC_PATH = (
    "/themes/infectious_disease/sub_themes/respiratory/topics/COVID-19"
    "/geography_types/Nation/geographies/England"
    "/metrics/COVID-19_testing_PCRcountByDay"
)


def fetch_all(url, params):
    """Follow the 'next' links and return every row of the metric."""
    rows = []
    while url:
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        payload = response.json()
        rows.extend(payload["results"])
        url = payload["next"]
        params = None
    return rows


if __name__ == "__main__":
    rows = fetch_all(BASE_URL + METRIC_PATH, {"page_size": 365})
    dates = [row["date"] for row in rows]
    missing = sum(row["metric_value"] is None for row in rows)
    delayed = sum(row.get("in_reporting_delay_period", False) for row in rows)
    print(f"Downloaded {len(rows)} rows")
    print(f"From {min(dates)} to {max(dates)}")
    print(f"Rows without a value: {missing}")
    print(f"Rows still in the reporting delay period: {delayed}")
