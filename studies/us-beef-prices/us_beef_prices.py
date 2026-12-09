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
import replication


if TYPE_CHECKING:
    from collections.abc import Sequence

OUT = Path(__file__).parent
# The series starts in January 1984.
FIRST_YEAR = 1984


def chart(points: Sequence[replication.Point], base: str) -> replication.Chart:
    """The chart, its title comparing the latest price with the `base` month's."""
    last = replication.latest(points)
    then = {point.period: point.value for point in points}[base]
    assert last.value is not None
    assert then is not None
    change = last.value / then - 1
    return replication.Chart(
        name="beef",
        kind="line",
        title=f"A pound of ground beef cost {abs(change):.0%}"
        f" {'more' if change >= 0 else 'less'} in {replication.spoken(last.period)}"
        f" than in {replication.spoken(base)}",
        subtitle="Average US price in dollars of a pound of 100% ground beef, monthly",
        unit="$",
        decimals=2,
        source="BLS, Average Price Data, series APU0000703112.",
        references=((replication.spoken(base), then),),
    )


def run(client: bls.BlsClient, out: Path, today: date) -> dict[str, object]:
    found = client.series([bls.GROUND_BEEF], FIRST_YEAR, today.year)
    points = replication.levels(found[bls.GROUND_BEEF])
    original = replication.read_original(OUT)
    return replication.publish(
        out, chart(points, min(original.values)), points, original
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
