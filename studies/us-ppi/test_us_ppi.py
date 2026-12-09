import pandas as pd
import pytest
import replication
import us_ppi


def _months(start: str, *values: float | None) -> list[replication.Point]:
    periods = pd.period_range(start, periods=len(values), freq="M")
    return [replication.Point(str(p), v) for p, v in zip(periods, values, strict=True)]


@pytest.mark.parametrize(
    ("values", "title"),
    [
        pytest.param(
            [8.0, *[2.0] * 14, 6.5],
            "Producer prices rose 6.5% in the year to April 2020,"
            " the most since January 2019",
            id="a rise not seen for over a year",
        ),
        pytest.param(
            [6.6, *[1.0] * 6, 6.5],
            "Producer prices rose 6.5% in the year to August 2019",
            id="a rise matched within the year is not a record",
        ),
        pytest.param(
            [-1.0, *[2.0] * 14, -3.5],
            "Producer prices fell 3.5% in the year to April 2020,"
            " the steepest fall since January 2019",
            id="a fall",
        ),
    ],
)
def test_the_title_dates_the_latest_year_on_year_change_by_its_last_match(
    values: list[float], title: str
) -> None:
    assert us_ppi.chart(_months("2019-01", *values)).title == title


def test_the_reference_line_is_the_average_before_2020() -> None:
    points = _months("2019-11", 1.0, 3.0, 50.0)

    chart = us_ppi.chart(points)

    ((label, value),) = chart.references
    assert label == "Average before 2020"
    assert value == pytest.approx(2.0)
