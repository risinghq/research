"""The monthly change in the U.S. Consumer Price Index, rebuilt from the BLS
series that Axios charted on 2026-11-10.

The change in a month is the seasonally adjusted index over the month before,
in percent. BLS revises the seasonal factors of the last five years each
February, so a rerun can differ from the post in months it already showed.
BLS collected no prices in October 2025, a lapse in appropriations, so October
and November 2025 have no monthly change.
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
FIRST_YEAR = 2000
# The monthly rise that compounds to the Federal Reserve's 2% a year.
TARGET_PACE = (1.02 ** (1 / 12) - 1) * 100


def months_above_pace(points: Sequence[replication.Point]) -> tuple[int, int]:
    """How many months of the latest year rose faster than `TARGET_PACE`, out of
    the months of that year with a value."""
    year = replication.latest(points).period[:4]
    valued = [p.value for p in points if p.period[:4] == year and p.value is not None]
    return sum(value > TARGET_PACE for value in valued), len(valued)


def how_often(above: int, valued: int) -> str:
    """ "every month", "most months", "half the months" or "fewer than half the
    months" for `above` out of `valued`; "no month" for none."""
    if above == 0:
        return "no month"
    if above == valued:
        return "every month"
    if above * 2 > valued:
        return "most months"
    return "half the months" if above * 2 == valued else "fewer than half the months"


def chart(points: Sequence[replication.Point]) -> replication.Chart:
    year = replication.latest(points).period[:4]
    often = how_often(*months_above_pace(points))
    return replication.Chart(
        name="cpi",
        kind="columns",
        title=f"Consumer prices rose faster than a 2% yearly pace in {often} of {year}",
        subtitle="Percent change from the month before in the prices of what US"
        " households buy, seasonally adjusted. The dashed line is the monthly"
        " rise that adds up to 2% in a year.",
        unit="%",
        decimals=1,
        source="BLS, Consumer Price Index, series CUSR0000SA0.",
        references=(("Pace of 2% a year", TARGET_PACE),),
    )


def run(client: bls.BlsClient, out: Path, today: date) -> dict[str, object]:
    # December of the year before gives the first year's January change.
    found = client.series([bls.CPI], FIRST_YEAR - 1, today.year)[bls.CPI]
    monthly = replication.changes(
        replication.levels(found),
        1,
        lambda now, before: round((now / before - 1) * 100, 5),
    )
    points = [p for p in monthly if p.period >= f"{FIRST_YEAR}-01"]
    return replication.publish(
        out, chart(points), points, replication.read_original(OUT)
    )


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Rebuild the CPI chart.")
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
