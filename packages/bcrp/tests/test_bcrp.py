from datetime import date
from typing import TYPE_CHECKING

import bcrp
import openpyxl


if TYPE_CHECKING:
    from pathlib import Path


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


def test_gdp_expectations_reads_each_block_and_settles_the_workbook_slips(
    tmp_path: Path,
) -> None:
    book = openpyxl.Workbook()
    sheet = book.active
    assert sheet is not None
    sheet.title = "PBI"
    rows: list[list[object]] = [
        ["Encuesta de Expectativas Macroeconómicas del PBI 1/"],
        ["Expectativas anuales del 2001"],
        # Two surveys in one month: the later one stands for it.
        ["9 de marzo del 2001", None, 0.025, None],
        ["29 de marzo del 2001", None, 0.02, None],
        ["Expectativas anuales del 2012"],
        ["31 de marzo del 2011", 0.06, 0.06, 0.065],
        ["28 de febrero del 2011", 0.06, 0.059, 0.065],
        ["31 de diciembre del 2012", 0.063, 0.062, 0.06],
        ["31 de enero del 2012", 0.064, 0.063, 0.055],
        ["Expectativas anuales de 2021"],
        ["31 de agosto de 2021", 0.09, 0.09, 0.06],
        ["30 de setiembre", 0.11, 0.1, 0.07],
        ["31 de dicembre de 2021", "n.d.", 0.13, 0.11],
        ["30 de noviembre 2021", None, None, None],
        ["Fuente: Encuesta de expectativas macroeconómicas BCRP."],
    ]
    for row in rows:
        sheet.append(row)
    path = tmp_path / "expectativas-pbi.xlsx"
    book.save(path)

    found = bcrp.gdp_expectations(path.read_bytes())

    assert [(e.target, e.month, e.financial) for e in found] == [
        (2001, "2001-03", 2.0),
        (2012, "2011-02", 5.9),
        (2012, "2011-03", 6.0),
        (2012, "2012-12", 6.2),
        (2012, "2013-01", 6.3),
        (2021, "2021-08", 9.0),
        (2021, "2021-09", 10.0),
        (2021, "2021-12", 13.0),
    ]
    assert found[-1] == bcrp.GrowthExpectation("2021-12", 2021, None, 13.0, 11.0)
