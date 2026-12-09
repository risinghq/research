"""The average U.S. price of a pound of ground beef, rebuilt from the BLS series
that Axios charted on 2026-11-07.

BLS publishes the average price itself, not seasonally adjusted, and does not
revise it. It collected no prices in October 2025, a lapse in
appropriations, so that month has no value.
"""

import argparse
import os
import sys

from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING

import bls
import figures
import replication


if TYPE_CHECKING:
    from collections.abc import Sequence

OUT = Path(__file__).parent
# The series starts in January 1984.
FIRST_YEAR = 1984


def moved_with(
    points: Sequence[replication.Point],
    prices: Sequence[replication.Point],
    base: str,
    start: float,
) -> list[replication.Point]:
    """What `start`, a price in the `base` month, would cost in each month of
    `points` had it moved with the index `prices`."""
    index = {point.period: point.value for point in prices}
    then = index[base]
    assert then is not None
    moved = []
    for point in points:
        value = index.get(point.period)
        price = None if value is None else round(start * value / then, 3)
        moved.append(replication.Point(point.period, price))
    return moved


def pace(beef_rise: float, prices_rise: float) -> str:
    """How fast the price rose against prices overall, as a title phrase."""
    if beef_rise <= prices_rise:
        return "no faster than"
    ratio = beef_rise / prices_rise
    if prices_rise <= 0 or ratio < 1.5:
        return "faster than"
    return f"{figures.times(ratio)} as fast as"


def chart(
    points: Sequence[replication.Point],
    prices: Sequence[replication.Point],
    base: str,
) -> replication.Chart:
    """The chart, its title comparing the rise in the price since the `base`
    month with the rise in the index `prices` of all consumer prices."""
    beef = {point.period: point.value for point in points}
    index = {point.period: point.value for point in prices}
    last = [
        point
        for point in points
        if point.value is not None and index.get(point.period) is not None
    ][-1]
    start, then = beef[base], index[base]
    assert last.value is not None
    assert start is not None
    assert then is not None
    now = index[last.period]
    assert now is not None
    return replication.Chart(
        name="beef",
        kind="line",
        title=f"Ground beef has risen {pace(last.value / start - 1, now / then - 1)}"
        f" prices overall since {replication.spoken(base)}",
        subtitle="Average US price in dollars of a pound of 100% ground beef,"
        " monthly, not seasonally adjusted. The grey line moves"
        f" {replication.spoken(base)}'s price with the consumer price index for"
        " all items.",
        unit="$",
        decimals=2,
        source="BLS, Average Price Data, series APU0000703112; Consumer Price"
        " Index, series CUUR0000SA0.",
        references=((f"Price in {replication.spoken(base)}", start),),
        context=(
            (
                "If it had risen with all prices",
                moved_with(points, prices, base, start),
            ),
        ),
    )


def run(client: bls.BlsClient, out: Path, today: date) -> dict[str, object]:
    found = client.series([bls.GROUND_BEEF, bls.CPI_UNADJUSTED], FIRST_YEAR, today.year)
    points = replication.levels(found[bls.GROUND_BEEF])
    prices = replication.levels(found[bls.CPI_UNADJUSTED])
    original = replication.read_original(OUT)
    return replication.publish(
        out, chart(points, prices, min(original.values)), points, original
    )


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Rebuild the ground beef chart.")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    client = bls.BlsClient(os.environ.get("BLS_API_KEY") or None)
    try:
        run(client, args.out, date.today())
    finally:
        client.close()
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
