"""Load the NHS England monthly A&E file into PostgreSQL."""

import os
from datetime import datetime

import psycopg
from dotenv import load_dotenv
from nhs_ae import FILE_PATH, FIRST_NUMBER_COLUMN, number, read_rows

INSERT_SQL = """
    INSERT INTO raw.nhs_ae_monthly
        (period_month, org_code, org_name, parent_org, measure, value)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON CONFLICT (period_month, org_code, measure)
    DO UPDATE SET
        org_name = EXCLUDED.org_name,
        parent_org = EXCLUDED.parent_org,
        value = EXCLUDED.value,
        loaded_at = now()
"""


def parse_period(text):
    """Turn 'MSitAE-OCTOBER-2026' into the date 2026-10-01."""
    month_and_year = text.split("-", 1)[1]
    return datetime.strptime(month_and_year, "%B-%Y").date()


def build_records(rows):
    """Turn each wide row into one record per measure."""
    records = []
    for row in rows:
        period = parse_period(row["Period"])
        code, name, parent = row["Org Code"], row["Org name"], row["Parent Org"]
        for measure in list(row)[FIRST_NUMBER_COLUMN:]:
            records.append((period, code, name, parent, measure, number(row, measure)))
    return records


def connect():
    """Open a database connection using the settings in the .env file."""
    load_dotenv()
    return psycopg.connect(
        host="127.0.0.1",
        port=5433,
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
    )


def main():
    """Read the file, drop the TOTAL row and save everything in one transaction."""
    rows = [row for row in read_rows(FILE_PATH) if row["Org Code"] != "TOTAL"]
    records = build_records(rows)
    with connect() as connection:
        connection.cursor().executemany(INSERT_SQL, records)
    print(f"Loaded {len(records)} records from {len(rows)} organisations")


if __name__ == "__main__":
    main()
