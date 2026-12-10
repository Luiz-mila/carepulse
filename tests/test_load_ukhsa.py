from load_ukhsa import build_records


def test_build_records_picks_the_stored_fields():
    row = {
        "metric": "COVID-19_testing_PCRcountByDay",
        "geography": "England",
        "stratum": "default",
        "sex": "all",
        "age": "all",
        "date": "2026-11-23",
        "metric_value": 38667,
        "in_reporting_delay_period": True,
        "something_else": "ignored",
    }
    assert build_records([row]) == [
        (
            "COVID-19_testing_PCRcountByDay",
            "England",
            "default",
            "all",
            "all",
            "2026-11-23",
            38667,
            True,
        )
    ]


def test_build_records_defaults_the_delay_flag_to_false():
    row = {
        "metric": "m",
        "geography": "g",
        "stratum": "s",
        "sex": "x",
        "age": "a",
        "date": "2026-11-23",
        "metric_value": 1,
    }
    assert build_records([row])[0][-1] is False
