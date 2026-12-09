import pandas as pd
import pytest
import replication
import us_homebuilder_sentiment


def _months(*values: float | None) -> list[replication.Point]:
    periods = pd.period_range("2024-01", periods=len(values), freq="M")
    return [replication.Point(str(p), v) for p, v in zip(periods, values, strict=True)]


@pytest.mark.parametrize(
    ("values", "title"),
    [
        pytest.param(
            [20, *[40] * 14, 30, 25],
            "Homebuilder confidence fell to 25 in May 2025,"
            " the lowest since January 2024",
            id="a fall to a low not seen for over a year",
        ),
        pytest.param(
            [10, *[40] * 7, 46, *[40] * 6, 30, 45],
            "Homebuilder confidence rose to 45 in May 2025",
            id="a rise matched within the year is not a record",
        ),
        pytest.param(
            [60, *[40] * 14, 30, 61],
            "Homebuilder confidence rose to 61 in May 2025,"
            " the highest since January 2024",
            id="a rise to a high",
        ),
        pytest.param(
            [40, 30, None],
            "Homebuilder confidence fell to 30 in February 2024,"
            " the lowest since January 2024",
            id="a month not yet published is skipped",
        ),
    ],
)
def test_the_title_gives_the_direction_and_dates_the_level_by_its_last_match(
    values: list[float | None], title: str
) -> None:
    assert us_homebuilder_sentiment.chart(_months(*values)).title == title


def test_the_even_line_is_the_reading_where_good_and_poor_balance() -> None:
    chart = us_homebuilder_sentiment.chart(_months(40, 30))

    assert chart.references == (("As many good as poor", 50.0),)
