"""Collect system metrics and store them in PostgreSQL."""

import os
import time

import psycopg
from dotenv import load_dotenv
from metrics import collect_snapshot

SLEEP_SECONDS = 5

INSERT_SQL = """
    INSERT INTO ops.system_metrics (
        collected_at, cpu_percent, ram_percent, disk_percent,
        temperature_c, process_count, download_kb_s, upload_kb_s
    ) VALUES (
        %(collected_at)s, %(cpu_percent)s, %(ram_percent)s, %(disk_percent)s,
        %(temperature_c)s, %(process_count)s, %(download_kb_s)s, %(upload_kb_s)s
    )
"""


def connect():
    """Open a database connection using the settings in the .env file."""
    load_dotenv()
    return psycopg.connect(
        host="127.0.0.1",
        port=5433,
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
        autocommit=True,
    )


def main():
    """Save one snapshot every few seconds until interrupted."""
    with connect() as connection:
        print("Collecting metrics. Press Ctrl+C to stop.")
        while True:
            snapshot = collect_snapshot()
            connection.execute(INSERT_SQL, snapshot)
            print(f"Saved  CPU {snapshot['cpu_percent']}%")
            time.sleep(SLEEP_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCollector stopped.")