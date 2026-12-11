import json

from typing import TYPE_CHECKING

import bcrp
import httpx2
import peru_growth_forecasts as study


if TYPE_CHECKING:
    from pathlib import Path


# Growth by year, in percent. The forecasts below miss 2009 and 2020 by far.
GROWTH = dict.fromkeys(range(1994, 2026), 3.0) | {2009: 1.0, 2020: -10.0}


def quarters() -> list[dict[str, object]]:
    level = 100.0
    periods: list[dict[str, object]] = []
    for year in range(1994, 2026):
        level *= 1 + GROWTH[year] / 100
        periods += [
            {"name": f"T{q}.{year % 100:02}", "values": [str(level)]}
            for q in range(1, 5)
        ]
    return periods


def bcrp_answer(request: httpx2.Request) -> httpx2.Response:
    assert study.GDP in request.url.path
    return httpx2.Response(200, json={"periods": quarters()})


def survey() -> list[bcrp.GrowthExpectation]:
    """Every year forecast from 23 months before its end. The financial
    system's forecast is a tenth of a point too high per month left, so it
    misses by 1.1 points in January; the other groups err the other way. Each
    forecast for a shock year is 3%."""
    rows = []
    for target in range(2000, 2026):
        for left in range(23, -1, -1):
            year, month = divmod(target * 12 + 11 - left, 12)
            error = 0.1 * left
            financial = 3.0 if target in study.SHOCKS else GROWTH[target] + error
            low = round(GROWTH[target] - error, 4)
            rows.append(
                bcrp.GrowthExpectation(
                    f"{year}-{month + 1:02}", target, low, round(financial, 4), low
                )
            )
    return rows


def test_a_run_measures_the_miss_by_year_and_by_months_left(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2026-09-30\n---\n", "utf-8")
    study.write_survey(tmp_path / study.SURVEY, survey())
    client = bcrp.BcrpClient(transport=httpx2.MockTransport(bcrp_answer))

    study.run(client, tmp_path)

    numbers = json.loads((tmp_path / "numbers.json").read_text("utf-8"))
    assert numbers["january_miss"]["2019"] == 1.1
    assert numbers["january_miss"]["2020"] == 13.0
    assert numbers["january"]["years_without_shocks"] == 23
    assert numbers["january"]["mean_abs_miss_without_shocks"] == 1.1
    curve = numbers["by_months_left"]
    assert 2020 not in curve["years"]
    assert curve["mean_abs_miss"]["23"] == 2.3
    assert curve["mean_abs_miss"]["0"] == 0.0
    assert numbers["eras_mean_miss"]["firms"]["2013-2019"] == -1.1
    # Only 2010 follows a year that grew differently: 2 points over 23 years.
    assert numbers["naive_mean_abs_miss"]["without_shocks"]["last_year"] == 0.09
    assert numbers["case"]["first"] == ["2022-01", 5.3]
    assert numbers["latest_survey"]["month"] == "2025-12"
    case = json.loads((tmp_path / "case.json").read_text("utf-8"))
    assert case["title"] == "Forecasts for 2023 fell from 5.3% to 3%"
    assert "data: 2025-12-31" in (tmp_path / "README.md").read_text("utf-8")


def test_the_survey_table_reads_back_what_was_written(tmp_path: Path) -> None:
    rows = [bcrp.GrowthExpectation("1999-07", 1999, None, 2.6, None)]
    study.write_survey(tmp_path / study.SURVEY, rows)
    assert study.read_survey(tmp_path / study.SURVEY) == rows
