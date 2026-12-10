from datetime import date

from load_nhs_ae import build_records, parse_period
from nhs_ae import number, percent_within_4_hours


def test_number_turns_an_empty_cell_into_zero():
    assert number({"x": ""}, "x") == 0
    assert number({"x": "12"}, "x") == 12


def test_percent_within_4_hours():
    assert percent_within_4_hours(100, 40) == 60.0


def test_parse_period_returns_the_first_day_of_the_month():
    assert parse_period("MSitAE-OCTOBER-2026") == date(2026, 10, 1)


def test_build_records_makes_one_record_per_measure():
    row = {
        "Period": "MSitAE-OCTOBER-2026",
        "Org Code": "R1A",
        "Org name": "TRUST ONE",
        "Parent Org": "NHS ENGLAND NORTH",
        "A&E attendances Type 1": "100",
        "Attendances over 4hrs Type 1": "",
    }
    records = build_records([row])
    assert records == [
        (
            date(2026, 10, 1),
            "R1A",
            "TRUST ONE",
            "NHS ENGLAND NORTH",
            "A&E attendances Type 1",
            100,
        ),
        (
            date(2026, 10, 1),
            "R1A",
            "TRUST ONE",
            "NHS ENGLAND NORTH",
            "Attendances over 4hrs Type 1",
            0,
        ),
    ]
