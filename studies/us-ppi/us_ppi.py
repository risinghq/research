"""The year-over-year change in the U.S. Producer Price Index for final demand,
rebuilt from the BLS series that Axios charted on 2026-11-13.

The change in a month is the seasonally adjusted index over the same month a
year before, in percent, as Axios computed it from FRED's copy of the series.
BLS marks the last four months preliminary and revises them, and it revises
the seasonal factors of the last five years each February.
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
# The final demand index starts in November 2009.
FIRST_YEAR = 2009
# The average before the pandemic is the yardstick for a normal year.
BASE_YEAR = "2020"


def chart(points: Sequence[replication.Point]) -> replication.Chart:
    last = replication.latest(points)
    assert last.value is not None
    high = last.value >= 0
    title = (
        f"Producer prices {'rose' if high else 'fell'} {abs(last.value):.1f}% in"
        f" the year to {replication.spoken(last.period)}"
    )
    record = replication.since(points, "most" if high else "steepest fall", high=high)
    before = [p.value for p in points if p.period < BASE_YEAR and p.value is not None]
    calm = sum(before) / len(before)
    return replication.Chart(
        name="ppi",
        kind="line",
        title=f"{title}, {record}" if record else title,
        subtitle="Percent change from a year before in the prices US producers"
        " get for goods, services and construction sold to final buyers."
        " Monthly, seasonally adjusted. The last four months are early estimates.",
        unit="%",
        decimals=1,
        source="BLS, Producer Price Index, series WPSFD4.",
        references=((f"Average before {BASE_YEAR}", calm),),
    )


def run(client: bls.BlsClient, out: Path, today: date) -> dict[str, object]:
    found = client.series([bls.PPI], FIRST_YEAR, today.year)[bls.PPI]
    points = replication.changes(
        replication.levels(found),
        12,
        lambda now, before: round((now / before - 1) * 100, 5),
    )
    return replication.publish(
        out, chart(points), points, replication.read_original(OUT)
    )


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Rebuild the PPI chart.")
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
