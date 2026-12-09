from dataclasses import dataclass
from datetime import date

import pandas as pd
import pytest
import replication


@dataclass(frozen=True)
class _Obs:
    day: date
    value: float
    preliminary: bool = False


def test_a_missing_month_leaves_a_gap_in_both_changes_that_span_it() -> None:
    # BLS published no index for October 2025.
    found = [
        _Obs(date(2025, 9, 1), 100.0),
        _Obs(date(2025, 11, 1), 102.0),
        _Obs(date(2025, 12, 1), 103.02, preliminary=True),
    ]

    points = replication.changes(
        replication.levels(found), 1, lambda now, before: now - before
    )

    assert [(p.period, p.value) for p in points] == [
        ("2025-10", None),
        ("2025-11", None),
        ("2025-12", pytest.approx(1.02)),
    ]
    assert points[-1].preliminary


def test_quarterly_observations_become_quarter_periods() -> None:
    found = [_Obs(date(2025, 10, 1), 1.2), _Obs(date(2026, 4, 1), 2.1)]

    points = replication.levels(found, quarterly=True)

    assert [(p.period, p.value) for p in points] == [
        ("2025-Q4", 1.2),
        ("2026-Q1", None),
        ("2026-Q2", 2.1),
    ]
    assert replication.period_end("2026-Q2") == date(2026, 6, 30)


@pytest.mark.parametrize(
    ("posted", "now", "expected"),
    [
        pytest.param(0.4, 0.35028, False, id="same at the posted decimal"),
        pytest.param(0.4, 0.34, True, id="changed at the posted decimal"),
        pytest.param(165000, 165000.0, False, id="whole number unchanged"),
        pytest.param(165000, 160000.0, True, id="whole number changed"),
        pytest.param(2.59481, 2.59482, True, id="five decimals changed"),
        pytest.param(0.4, None, True, id="no value now"),
    ],
)
def test_a_value_is_revised_only_when_it_differs_at_the_posted_precision(
    posted: float, now: float | None, expected: bool
) -> None:
    assert replication.revised(posted, now) is expected


@pytest.mark.parametrize(
    ("period", "said"),
    [("2026-10", "October 2026"), ("2026-Q3", "the third quarter of 2026")],
)
def test_a_period_reads_as_a_reader_says_it(period: str, said: str) -> None:
    assert replication.spoken(period) == said


def _months(*values: float | None) -> list[replication.Point]:
    periods = pd.period_range("2024-01", periods=len(values), freq="M")
    return [replication.Point(str(p), v) for p, v in zip(periods, values, strict=True)]


def test_the_latest_value_is_dated_by_the_last_month_that_reached_it() -> None:
    points = _months(9, *[5] * 14, 8, None)

    assert replication.since(points, "highest", high=True) == (
        "the highest since January 2024"
    )


def test_a_value_never_reached_before_is_dated_by_the_first_month() -> None:
    points = _months(3, 2, 1)

    assert replication.since(points, "lowest", high=False) == (
        "the lowest since January 2024"
    )


def test_a_value_matched_within_the_year_is_not_news() -> None:
    points = _months(*[1] * 12, 9, 5, 8)

    assert replication.since(points, "highest", high=True) is None


def test_a_context_series_is_drawn_grey_beside_the_latest_estimate() -> None:
    points = _months(1, None, 3)
    chart = replication.Chart(
        "demo",
        "line",
        "Title",
        "Subtitle",
        "$",
        2,
        "Source",
        context=(("Prices overall", _months(1, 1.5, 2)),),
    )
    original = replication.Original("Axios", "2026-01-01", {"2024-01": 1})

    file = replication.chart_file(chart, points, original)

    series = file["series"]
    assert isinstance(series, list)
    assert [s["label"] for s in series] == ["Latest estimate", "Prices overall"]
    assert "context" not in series[0]
    assert series[1]["context"] is True
    assert [p["y"] for p in series[1]["points"]] == [1, 1.5, 2]
