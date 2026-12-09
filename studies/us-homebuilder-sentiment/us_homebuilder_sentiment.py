"""The NAHB/Wells Fargo Housing Market Index, rebuilt from NAHB's history table
that Axios charted on 2026-11-18.

The index is seasonally adjusted, and NAHB revises past months when it
re-estimates the seasonal factors.
"""

import argparse
import sys

from pathlib import Path
from typing import TYPE_CHECKING

import nahb
import replication


if TYPE_CHECKING:
    from collections.abc import Sequence

OUT = Path(__file__).parent


def chart(points: Sequence[replication.Point]) -> replication.Chart:
    *_, before, last = [point for point in points if point.value is not None]
    assert last.value is not None
    assert before.value is not None
    high = last.value >= before.value
    title = (
        f"Homebuilder confidence {'rose' if high else 'fell'} to {last.value:.0f}"
        f" in {replication.spoken(last.period)}"
    )
    record = replication.since(points, "highest" if high else "lowest", high=high)
    return replication.Chart(
        name="hmi",
        kind="line",
        title=f"{title}, {record}" if record else title,
        subtitle="Monthly survey of US builders of single-family homes,"
        " seasonally adjusted. Above 50, more builders rate the market good than"
        " poor.",
        unit="",
        decimals=0,
        source="NAHB/Wells Fargo Housing Market Index, used with permission.",
        references=(("As many good as poor", 50.0),),
    )


def run(client: nahb.NahbClient, out: Path) -> dict[str, object]:
    points = replication.levels(client.history())
    return replication.publish(
        out, chart(points), points, replication.read_original(OUT)
    )


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Rebuild the homebuilder chart.")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    client = nahb.NahbClient()
    try:
        run(client, args.out)
    finally:
        client.close()
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
