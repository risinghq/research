import json

from pathlib import Path

import bvl_earnings as earnings
import numpy as np
import pandas as pd


def _pct(value: float) -> str:
    return f"{'\u2212' if value < 0 else '+'}{abs(value) * 100:.2f}%"


def test_readme_reports_the_numbers_the_script_wrote() -> None:
    out = Path(earnings.__file__).parent
    numbers = json.loads((out / "numbers.json").read_text())
    readme = (out / "README.md").read_text()

    assert f"{numbers['events']:,}" in readme

    terciles = numbers["reaction"]["overall"]["terciles"]
    m = "\u2212"
    windows = {
        f"Days {m}5 to {m}1": "pre",
        "Days 0 to 1": "reaction",
        "Days 2 to 60": "drift",
    }
    for label, key in windows.items():
        row = next(line for line in readme.splitlines() if label in line)
        cell = terciles[key]
        assert _pct(cell["difference"]) in row
        assert f"{_pct(cell['low'])[:-1]}, {_pct(cell['high'])[:-1]}" in row


def test_due_days_match_the_smv_2021_calendar() -> None:
    ends = ["2020-12-31", "2021-03-31", "2021-06-30", "2021-09-30", "2021-12-31"]
    statements = pd.DataFrame(
        {
            "quarter_end": pd.to_datetime(ends * 2),
            "quarter": [4, 1, 2, 3, 4] * 2,
            "consolidated": [False] * 5 + [True] * 5,
        }
    )
    published = [
        # Individual, then consolidated, as in the SMV calendar.
        "2021-02-15", "2021-04-30", "2021-08-02", "2021-11-02", "2022-02-15",
        "2021-03-01", "2021-05-17", "2021-08-16", "2021-11-15", "2022-03-01",
    ]  # fmt: skip
    assert list(earnings.due(statements)) == list(pd.to_datetime(published))


def test_due_days_match_the_smv_2026_calendar() -> None:
    statements = pd.DataFrame(
        {
            "quarter_end": pd.to_datetime(
                ["2025-12-31", "2026-06-30", "2026-09-30", "2026-12-31"]
            ),
            "quarter": [4, 2, 3, 4],
            "consolidated": [True, False, False, True],
        }
    )
    # BVL quotes have no market day from 27 July to 3 August 2026; the limit
    # still falls on 31 July.
    published = ["2026-03-02", "2026-07-31", "2026-11-02", "2027-03-01"]
    assert list(earnings.due(statements)) == list(pd.to_datetime(published))


def test_a_decreed_non_working_day_moves_the_limit() -> None:
    # DS 002-2019-PCM closed Thursday 31 October 2019; 1 November is a holiday.
    statements = pd.DataFrame(
        {
            "quarter_end": [pd.Timestamp("2019-09-30")],
            "quarter": [3],
            "consolidated": [False],
        }
    )
    assert earnings.due(statements).iloc[0] == pd.Timestamp("2019-11-04")


def test_filing_day_title_names_the_mode_day() -> None:
    assert (
        earnings.filing_day_title(0)
        == "Companies file on the due day more than on any other day"
    )
    assert "day -1" in earnings.filing_day_title(-1)


def test_drift_title_states_the_gap() -> None:
    assert "7 points" in earnings.drift_title(6.6)
    assert earnings.drift_title(6.6).startswith("Stocks with good earnings news")


def test_thin_drift_title_claims_only_what_the_data_show() -> None:
    # Thin stocks drift clearly more: the mechanism claim.
    assert "rarely trade" in earnings.thin_drift_title(5.2, 2.9)
    # Both groups drift alike: the honest fallback, not the mechanism claim.
    assert "similar" in earnings.thin_drift_title(4.0, 3.5)


def test_news_needs_the_same_quarter_a_year_before_in_the_same_currency() -> None:
    statements = pd.DataFrame(
        {
            "rpj": ["A", "A", "B", "B", "C"],
            "consolidated": [False] * 5,
            "quarter": [2] * 5,
            "year": [2019, 2020, 2019, 2020, 2020],
            "currency": ["PEN", "PEN", "PEN", "USD", "PEN"],
            "net_income": [10.0, 30.0, 5.0, 6.0, 1.0],
            "assets": [200.0, 250.0, 100.0, 100.0, 50.0],
        }
    )
    news = earnings.news(statements)
    # A grew 20 on 200 of year-earlier assets; B switched to dollars; C is new.
    assert np.isnan(news.iloc[0])
    assert news.iloc[1] == 0.1
    assert news.iloc[2:].isna().all()
