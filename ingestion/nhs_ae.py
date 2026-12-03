"""Read the NHS England monthly A&E file and print a quick quality summary."""

import csv

FILE_PATH = "data/raw/ae_monthly.csv"
FIRST_NUMBER_COLUMN = 4
ATTENDANCES = "A&E attendances Type 1"
OVER_4_HOURS = "Attendances over 4hrs Type 1"


def read_rows(path):
    """Return the file as a list of dictionaries, one per organisation."""
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def number(row, column):
    """Return a cell as an integer (an empty cell counts as 0)."""
    return int(row[column] or 0)


def percent_within_4_hours(attendances, over_4_hours):
    """Share of attendances that were finished within 4 hours."""
    return 100 * (attendances - over_4_hours) / attendances


if __name__ == "__main__":
    all_rows = read_rows(FILE_PATH)
    total_rows = [row for row in all_rows if row["Org Code"] == "TOTAL"]
    rows = [row for row in all_rows if row["Org Code"] != "TOTAL"]
    cols = list(rows[0])[FIRST_NUMBER_COLUMN:]

    blanks = sum(1 for row in rows for col in cols if not row[col].strip())
    negatives = sum(1 for row in rows for col in cols if number(row, col) < 0)
    codes = [row["Org Code"] for row in rows]

    print(f"Periods in the file: {sorted({row['Period'] for row in rows})}")
    print(f"Organisations: {len(rows)} | different org codes: {len(set(codes))}")
    print(f"Blank cells: {blanks} | negative cells: {negatives}")

    attendances = sum(number(row, ATTENDANCES) for row in rows)
    over_4_hours = sum(number(row, OVER_4_HOURS) for row in rows)
    print(f"\nType 1 attendances (sum of organisations): {attendances:,}")
    if total_rows:
        reported = number(total_rows[0], ATTENDANCES)
        print(f"Type 1 attendances (TOTAL row of the file): {reported:,}")
    print(f"Within 4 hours: {percent_within_4_hours(attendances, over_4_hours):.1f}%")

    busiest = sorted(rows, key=lambda row: number(row, ATTENDANCES), reverse=True)
    print("\nBusiest organisations (Type 1):")
    for row in busiest[:5]:
        count = number(row, ATTENDANCES)
        pct = percent_within_4_hours(count, number(row, OVER_4_HOURS))
        print(f"  {row['Org Code']}  {count:>7,}  {pct:5.1f}%  {row['Org name']}")
