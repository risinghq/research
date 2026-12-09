import pytest
import replication
import us_beef_prices


def _months(*values: float | None) -> list[replication.Point]:
    return [
        replication.Point(f"2026-{month:02d}", value)
        for month, value in enumerate(values, start=1)
    ]


@pytest.mark.parametrize(
    ("beef", "prices", "title"),
    [
        pytest.param(
            (5.0, 7.0),
            (100.0, 112.0),
            "Ground beef has risen more than 3 times as fast as prices overall"
            " since January 2026",
            id="a multiple of prices overall",
        ),
        pytest.param(
            (5.0, 5.5),
            (100.0, 108.0),
            "Ground beef has risen faster than prices overall since January 2026",
            id="faster, but by less than half again",
        ),
        pytest.param(
            (5.0, 5.2),
            (100.0, 105.0),
            "Ground beef has risen no faster than prices overall since January 2026",
            id="slower",
        ),
        pytest.param(
            (5.0, 5.5),
            (100.0, 99.0),
            "Ground beef has risen faster than prices overall since January 2026",
            id="prices overall fell",
        ),
        pytest.param(
            (5.0, 7.0, None),
            (100.0, 112.0, 150.0),
            "Ground beef has risen more than 3 times as fast as prices overall"
            " since January 2026",
            id="a month without a beef price is skipped",
        ),
    ],
)
def test_the_title_compares_the_rise_in_beef_with_the_rise_in_all_prices(
    beef: tuple[float | None, ...], prices: tuple[float, ...], title: str
) -> None:
    chart = us_beef_prices.chart(_months(*beef), _months(*prices), "2026-01")

    assert chart.title == title


def test_the_grey_line_moves_the_base_price_with_all_prices_and_gaps_with_them() -> (
    None
):
    beef = _months(5.0, None, 6.0, 7.0)
    prices = _months(100.0, 110.0, None, 120.0)

    chart = us_beef_prices.chart(beef, prices, "2026-01")

    ((label, moved),) = chart.context
    assert label == "If it had risen with all prices"
    assert [(p.period, p.value) for p in moved] == [
        ("2026-01", 5.0),
        ("2026-02", 5.5),
        ("2026-03", None),
        ("2026-04", 6.0),
    ]
