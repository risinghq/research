import pytest
import replication
import us_cpi


def _year(*values: float | None) -> list[replication.Point]:
    return [
        replication.Point(f"2026-{month:02d}", value)
        for month, value in enumerate(values, start=1)
    ]


@pytest.mark.parametrize(
    ("values", "title"),
    [
        pytest.param(
            (0.3, 0.4, 0.2),
            "Consumer prices rose faster than a 2% yearly pace in every month of 2026",
            id="every month",
        ),
        pytest.param(
            (0.3, 0.1, 0.4),
            "Consumer prices rose faster than a 2% yearly pace in most months of 2026",
            id="most months",
        ),
        pytest.param(
            (0.3, 0.1),
            "Consumer prices rose faster than a 2% yearly pace in half the months"
            " of 2026",
            id="half the months",
        ),
        pytest.param(
            (0.3, 0.1, -0.2),
            "Consumer prices rose faster than a 2% yearly pace in fewer than half"
            " the months of 2026",
            id="fewer than half",
        ),
        pytest.param(
            (0.1, -0.2),
            "Consumer prices rose faster than a 2% yearly pace in no month of 2026",
            id="no month",
        ),
        pytest.param(
            (0.3, 0.1, None, 0.4),
            "Consumer prices rose faster than a 2% yearly pace in most months of 2026",
            id="a month without an index is not counted",
        ),
    ],
)
def test_the_title_counts_the_months_of_the_year_above_the_two_percent_pace(
    values: tuple[float | None, ...], title: str
) -> None:
    assert us_cpi.chart(_year(*values)).title == title


def test_the_pace_line_is_the_monthly_rise_that_adds_up_to_two_percent_a_year() -> None:
    (label, pace), *rest = us_cpi.chart(_year(0.3)).references

    assert not rest
    assert label == "Pace of 2% a year"
    assert (1 + pace / 100) ** 12 == pytest.approx(1.02)


def test_only_the_latest_year_is_counted() -> None:
    earlier = [replication.Point("2025-12", 0.5), *_year(0.1)]

    assert us_cpi.months_above_pace(earlier) == (0, 1)
