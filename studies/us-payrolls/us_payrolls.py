"""The monthly change in U.S. nonfarm payrolls, rebuilt from the BLS series that
Axios charted on 2026-11-06.

The change in a month is the seasonally adjusted level less the month before,
in jobs; BLS publishes the level in thousands. Each jobs report revises the
two months before it, and the annual benchmark in February revises years, so
a rerun can differ from the post in months it already showed.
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
# The last full year before the pandemic, the yardstick for a normal pace.
BASE_YEAR = "2019"


def average(points: Sequence[replication.Point], year: str) -> float:
    """The mean monthly change of the months of `year` with a value."""
    valued = [p.value for p in points if p.period[:4] == year and p.value is not None]
    return sum(valued) / len(valued)


def against(ratio: float) -> str:
    """A pace as a reader compares it: "under half", "about as fast as" or
    "more than twice" a base pace, "a reversal of" it when jobs were lost."""
    if ratio < 0:
        return "a reversal of"
    if ratio < 0.5:
        return "under half"
    if ratio < 0.9:
        return "below"
    if ratio <= 1.1:
        return "about as fast as"
    return "above" if ratio < 2 else "more than twice"


def chart(points: Sequence[replication.Point]) -> replication.Chart:
    last = replication.latest(points)
    year = last.period[:4]
    now, base = average(points, year), average(points, BASE_YEAR)
    months = sum(p.period[:4] == year for p in points)
    span = f"so far in {year}" if months < 12 else f"in {year}"
    verb = "added" if now >= 0 else "cut"
    return replication.Chart(
        name="payrolls",
        kind="columns",
        title=f"US employers {verb} {abs(round(now, -3)):,.0f} jobs a month {span},"
        f" {against(now / base)} the {BASE_YEAR} pace",
        subtitle="Change from the month before in jobs on payrolls outside"
        " farming, seasonally adjusted. The last two months are early estimates.",
        unit="jobs",
        decimals=0,
        source="BLS, Current Employment Statistics, series CES0000000001.",
        references=((f"Average of {BASE_YEAR}", round(base, -3)),),
    )


def run(client: bls.BlsClient, out: Path, today: date) -> dict[str, object]:
    # December of the year before gives the first year's January change.
    found = client.series([bls.PAYROLLS], FIRST_YEAR - 1, today.year)[bls.PAYROLLS]
    jobs = replication.changes(
        replication.levels(found), 1, lambda now, before: round((now - before) * 1000)
    )
    points = [p for p in jobs if p.period >= f"{FIRST_YEAR}-01"]
    return replication.publish(
        out, chart(points), points, replication.read_original(OUT)
    )


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Rebuild the payrolls chart.")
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
