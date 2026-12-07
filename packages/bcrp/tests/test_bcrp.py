from datetime import date

import bcrp


def test_period_day_reads_spanish_months_across_the_century() -> None:
    assert bcrp.period_day("02.Ene.97") == date(1997, 1, 2)
    assert bcrp.period_day("30.Set.19") == date(2019, 9, 30)


def test_period_name_reads_months_quarters_and_years_across_the_century() -> None:
    assert bcrp.period_name("Sep.2026") == "2026-09"
    assert bcrp.period_name("Ago.2026") == "2026-08"
    assert bcrp.period_name("T3.26") == "2026-Q3"
    assert bcrp.period_name("T1.80") == "1980-Q1"
    assert bcrp.period_name("2025") == "2025"


def test_parse_periods_skips_unpublished_periods() -> None:
    body = {
        "periods": [
            {"name": "T2.26", "values": ["17.76"]},
            {"name": "T3.26", "values": ["n.d."]},
        ]
    }
    assert bcrp.parse_periods(body) == [("2026-Q2", 17.76)]


def test_parse_series_skips_unpublished_and_corrupt_days() -> None:
    body = {
        "periods": [
            {"name": "13.Set.17", "values": ["3.75"]},
            {"name": "14.Set.17", "values": ["3.7512301,2011-04-07,3.75"]},
            {"name": "15.Set.17", "values": ["n.d."]},
        ]
    }
    assert bcrp.parse_series(body) == [(date(2017, 9, 13), 3.75)]
