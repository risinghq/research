import json

from datetime import date
from typing import TYPE_CHECKING

import figures
import pandas as pd
import pytest


if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    ("value", "kind", "expected"),
    [
        (2014, "year", "2014"),
        (pd.Timestamp("2014-09-30"), "quarter", "2014-Q3"),
        (pd.Period("2014-09", freq="M"), "month", "2014-09"),
        ("2014-09-03", "day", "2014-09-03"),
        (-3, "number", -3),
        (0.5, "number", 0.5),
        ("state", "category", "state"),
    ],
)
def test_an_x_value_takes_the_chart_file_format_of_its_axis(
    value: object, kind: figures.XKind, expected: object
) -> None:
    assert figures.x_value(value, kind) == expected


def test_a_period_reads_as_words_in_a_title() -> None:
    assert figures.month_label("2026-02") == "February 2026"
    assert figures.quarter_label("2026-Q3") == "September 2026"
    assert figures.day_label(date(2026, 12, 4)) == "4 December 2026"
    assert figures.day_label("2026-01-05", year=False) == "5 January"


@pytest.mark.parametrize(
    ("ratio", "expected"),
    [
        (5.0, "5 times"),
        (7.7, "nearly 8 times"),
        (5.4, "more than 5 times"),
        (2.2, "more than twice"),
        (1.98, "twice"),
    ],
)
def test_a_ratio_reads_as_a_whole_multiple(ratio: float, expected: str) -> None:
    assert figures.times(ratio) == expected


def test_a_line_chart_writes_gaps_as_null_and_snaps_marks_to_the_axis(
    tmp_path: Path,
) -> None:
    months = pd.date_range("2015-06-01", periods=4, freq="MS")
    values = pd.Series([1.0, float("nan"), 2.123456789, 3.0], months)

    path = figures.lines(
        tmp_path,
        "monthly",
        {"Monthly": values},
        figures.Style("Title", "Subtitle", "Source."),
        figures.Axis("month"),
        marks={"2015-07-15": "mid July"},
        span=("2015-06-03", "2015-09-30", "review"),
    )

    chart = json.loads(path.read_text("utf-8"))
    assert chart["x"] == {"kind": "period"}
    assert chart["series"][0]["points"][1:3] == [
        {"x": "2015-07", "y": None},
        {"x": "2015-08", "y": 2.12346},
    ]
    # A mark inside a month lands on that month, the axis's own x.
    assert chart["marks"] == [{"x": "2015-07", "label": "mid July"}]
    assert chart["span"] == {"from": "2015-06", "to": "2015-09", "label": "review"}
    with pytest.raises(ValueError, match="after the last x"):
        figures.snap("2016-01-01", ["2015-06", "2015-09"], "month")


def test_a_daily_chart_opens_on_the_first_trading_day_of_its_view() -> None:
    points = [{"x": "2025-12-31", "y": 1.0}, {"x": "2026-01-02", "y": 2.0}]

    chart = figures.chart(
        "line",
        figures.Style("Title", "Subtitle", "Source."),
        figures.Axis("day"),
        [{"label": "Daily", "points": points}],
        view="2026-01-01",
    )

    assert chart["view"] == "2026-01-02"


def test_a_line_chart_carries_context_series_intervals_and_guides(
    tmp_path: Path,
) -> None:
    years = [2023, 2024, 2025]
    focus = pd.Series([2.0, 3.0, 4.0], years)

    path = figures.lines(
        tmp_path,
        "peers",
        {"Peru": focus, "Chile": pd.Series([1.0, 1.5, 2.0], years)},
        figures.Style("Title", "Subtitle", "Source.", unit="%"),
        figures.Axis("year"),
        context=["Chile"],
        intervals={
            "Peru": (
                pd.Series([1.5, float("nan"), 3.0], years),
                pd.Series([2.5, 3.5, 5.0], years),
            )
        },
        references={"Average": 2.5},
        zones={"Target range": (1.0, 3.0)},
    )

    chart = json.loads(path.read_text("utf-8"))
    peru, chile = chart["series"]
    assert "context" not in peru
    assert chile["context"] is True
    # A point with a missing bound gets no interval, so the band breaks there.
    assert peru["points"] == [
        {"x": "2023", "y": 2.0, "low": 1.5, "high": 2.5},
        {"x": "2024", "y": 3.0},
        {"x": "2025", "y": 4.0, "low": 3.0, "high": 5.0},
    ]
    assert chart["references"] == [{"y": 2.5, "label": "Average"}]
    assert chart["zones"] == [{"from": 1.0, "to": 3.0, "label": "Target range"}]
    with pytest.raises(ValueError, match="context names no series"):
        figures.lines(
            tmp_path,
            "bad",
            {"Peru": focus},
            figures.Style("Title", "Subtitle", "Source."),
            figures.Axis("year"),
            context=["Bolivia"],
        )
