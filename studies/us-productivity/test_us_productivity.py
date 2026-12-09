import pytest
import replication
import us_productivity


def _quarters(*values: float | None) -> list[replication.Point]:
    return [
        replication.Point(f"2026-Q{quarter}", value)
        for quarter, value in enumerate(values, start=1)
    ]


@pytest.mark.parametrize(
    ("values", "title"),
    [
        pytest.param(
            (1.0, 4.9),
            "Output per hour of work grew at a 4.9% yearly pace in the second"
            " quarter of 2026",
            id="growth",
        ),
        pytest.param(
            (1.0, -2.3),
            "Output per hour of work fell at a 2.3% yearly pace in the second"
            " quarter of 2026",
            id="a fall",
        ),
        pytest.param(
            (1.0, 2.0, None),
            "Output per hour of work grew at a 2.0% yearly pace in the second"
            " quarter of 2026",
            id="a quarter not yet published is skipped",
        ),
    ],
)
def test_the_title_gives_the_latest_quarters_yearly_pace(
    values: tuple[float | None, ...], title: str
) -> None:
    assert us_productivity.chart(_quarters(*values)).title == title


def test_the_reference_line_is_the_average_of_every_published_quarter() -> None:
    chart = us_productivity.chart(_quarters(1.0, None, 2.0, 6.0))

    ((label, value),) = chart.references
    assert label == "Average since 2000"
    assert value == pytest.approx(3.0)
