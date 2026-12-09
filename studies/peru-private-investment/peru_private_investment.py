"""Peru's private investment from the BCRP's national accounts and business
expectations survey.

BCRP publishes the quarterly growth rate a few weeks after each quarter ends
and revises earlier quarters with each release.
"""

import argparse
import json
import sys

from pathlib import Path
from typing import TYPE_CHECKING

import bcrp
import figures
import replication


if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

OUT = Path(__file__).parent
SOURCE = "BCRP, BCRPData"
PRIVATE = "PN02522AQ"
PUBLIC = "PN02523AQ"
# Gross fixed private investment, percent of nominal GDP, quarterly.
PRIVATE_SHARE = "PN02556AQ"
# The survey's investment index by sector, for the next three and the next
# twelve months; BCRPData has no total.
SECTORS = {
    "PD41404AM": "Mining and hydrocarbons",
    "PD41412AM": "Manufacturing",
    "PD41420AM": "Construction",
    "PD41428AM": "Commerce",
    "PD41436AM": "Services",
}
SECTORS_12M = {
    "PD41405AM": "Mining and hydrocarbons",
    "PD41413AM": "Manufacturing",
    "PD41421AM": "Construction",
    "PD41429AM": "Commerce",
    "PD41437AM": "Services",
}
# The survey's total index of what firms expect of the economy. The
# twelve-month series starts in June 2008.
CONFIDENCE = {
    "PD38045AM": "Next three months",
    "PD37981AM": "Next twelve months",
}
FIRST = "2000-1"


def points(values: Sequence[tuple[str, float]]) -> list[dict[str, object]]:
    return [{"x": x, "y": figures.y_value(y)} for x, y in values]


def running(values: Sequence[tuple[str, float]], floor: float) -> int:
    """How many periods in a row, up to the last, were at `floor` or more."""
    count = 0
    for _, y in reversed(values):
        if y < floor:
            break
        count += 1
    return count


def growth_title(private: Sequence[tuple[str, float]]) -> str:
    streak = running(private, 10)
    if streak >= 2:
        return (
            f"Private investment has grown 10% or more for {streak} quarters in a row"
        )
    return f"Private investment grew {private[-1][1]:.1f}% in a year"


def share_title(mean: Sequence[tuple[str, float]]) -> str:
    quarter, value = mean[-1]
    peak_quarter, _ = max(mean, key=lambda t: t[1])
    if peak_quarter == quarter:
        return f"Private investment is the largest share of Peru's economy since at least {mean[0][0][:4]}"
    return (
        f"Private investment is {value:.1f}% of Peru's economy, "
        f"below its {peak_quarter[:4]} peak"
    )


def growth_chart(private: Sequence[tuple[str, float]]) -> dict[str, object]:
    return figures.chart(
        "columns",
        figures.Style(
            growth_title(private),
            "Gross fixed private investment, real, percent change on the same "
            "quarter a year before",
            SOURCE,
            "%",
            1,
        ),
        figures.Axis("quarter"),
        [{"label": "Latest estimate", "points": points(private)}],
        view="2022-Q1",
        references={"10%": 10},
    )


def trailing_mean(
    values: Sequence[tuple[str, float]], n: int
) -> list[tuple[str, float]]:
    return [
        (values[i][0], sum(v for _, v in values[i - n + 1 : i + 1]) / n)
        for i in range(n - 1, len(values))
    ]


def share_chart(share: Sequence[tuple[str, float]]) -> dict[str, object]:
    mean = trailing_mean(share, 4)
    return figures.chart(
        "line",
        figures.Style(
            share_title(mean),
            "Gross fixed private investment over nominal GDP, mean of the last "
            "four quarters",
            SOURCE,
            "%",
            1,
        ),
        figures.Axis("quarter"),
        [{"label": "Share of GDP", "points": points(mean)}],
    )


def weakest(sectors: Mapping[str, Sequence[tuple[str, float]]]) -> str:
    return min(sectors, key=lambda code: sectors[code][-1][1])


def expectations_title(sectors: Mapping[str, Sequence[tuple[str, float]]]) -> str:
    below = [code for code, values in sectors.items() if values[-1][1] < 50]
    if not below:
        return "No sector's firms plan to invest less"
    if len(below) == 1:
        return f"{SECTORS[below[0]]} is the only sector whose firms plan to invest less"
    return f"Firms in {len(below)} of {len(sectors)} sectors plan to invest less"


def expectations_chart(
    sectors: Mapping[str, Sequence[tuple[str, float]]],
) -> dict[str, object]:
    first = weakest(sectors)
    ordered = [first, *(code for code in sectors if code != first)]
    return figures.chart(
        "line",
        figures.Style(
            expectations_title(sectors),
            "Firms' investment plans for the next three months, index of the "
            "central bank's monthly business survey by sector; above 50, more "
            "firms expect to invest more than less",
            SOURCE,
        ),
        figures.Axis("month"),
        [{"label": SECTORS[code], "points": points(sectors[code])} for code in ordered],
        view="2022-01",
        references={"As many more as less": 50},
    )


def shared(
    series: Mapping[str, Sequence[tuple[str, float]]],
) -> dict[str, list[tuple[str, float]]]:
    """Each series cut to the periods every series has: a line chart's series
    share one x."""
    common = set.intersection(*({x for x, _ in v} for v in series.values()))
    return {k: [(x, y) for x, y in v if x in common] for k, v in series.items()}


def confidence_title(values: Sequence[tuple[str, float]]) -> str:
    """The three-month index: its peak of the last twelve months, against the
    last month as high, and where it stands now."""
    numbers = confidence_numbers(values)
    peak = str(numbers["peak"])
    before = numbers["peak_last_as_high"]
    if peak != values[-1][0]:
        return (
            "Firms have grown less hopeful about Peru's economy since "
            f"{figures.month_label(peak)}"
        )
    if before:
        return (
            "Firms are the most hopeful about Peru's economy since "
            f"{figures.month_label(str(before))}"
        )
    return "Firms are the most hopeful about Peru's economy on record"


def confidence_chart(
    confidence: Mapping[str, Sequence[tuple[str, float]]], title: str
) -> dict[str, object]:
    return figures.chart(
        "line",
        figures.Style(
            title,
            "What Peru's firms expect of the economy, index of the central "
            "bank's monthly business survey; above 50, more firms expect it to "
            "improve than to worsen",
            SOURCE,
        ),
        figures.Axis("month"),
        [
            {"label": CONFIDENCE[code], "points": points(values)}
            for code, values in confidence.items()
        ],
        view="2019-10",
        references={"As many better as worse": 50},
    )


def last_as_high(values: Sequence[tuple[str, float]], month: str) -> str | None:
    """The last month before `month` whose value was at least `month`'s."""
    level = dict(values)[month]
    earlier = [x for x, y in values if x < month and y >= level]
    return earlier[-1] if earlier else None


def confidence_numbers(values: Sequence[tuple[str, float]]) -> dict[str, object]:
    """The last twelve months, and the peak among them with the last earlier
    month that was as high."""
    last_year, last_month = map(int, values[-1][0].split("-"))
    start = (
        f"{last_year - 1}-{last_month + 1:02}" if last_month < 12 else f"{last_year}-01"
    )
    year = [(x, y) for x, y in values if x >= start]
    peak = max(year, key=lambda t: t[1])[0]
    return {
        "months": {x: round(y, 1) for x, y in year},
        "peak": peak,
        "peak_last_as_high": last_as_high(values, peak),
    }


def highest_since(values: Sequence[tuple[str, float]], quarter: str) -> list[str]:
    """The quarters from 2010 on whose growth beat `quarter`'s."""
    level = dict(values)[quarter]
    return [x for x, y in values if x >= "2010" and y > level]


def date_readme(out: Path, month: str) -> None:
    """Set the README's `data` line to the last day of `month`, the newest
    period any chart shows."""
    readme = out / "README.md"
    if readme.exists():
        day = replication.period_end(month)
        text = readme.read_text(encoding="utf-8")
        readme.write_text(replication.set_data_date(text, day), encoding="utf-8")


def run(client: bcrp.BcrpClient, out: Path) -> dict[str, object]:
    last = "2030-4"
    private = client.periods(PRIVATE, FIRST, last)
    public = client.periods(PUBLIC, FIRST, last)
    share = client.periods(PRIVATE_SHARE, "1990-1", last)
    sectors = {code: client.periods(code, "2013-7", "2030-12") for code in SECTORS}
    sectors_12m = {
        code: client.periods(code, "2013-7", "2030-12") for code in SECTORS_12M
    }
    confidence = {
        code: client.periods(code, "2002-1", "2030-12") for code in CONFIDENCE
    }
    charts = {
        "growth": growth_chart(private),
        "share": share_chart(share),
        "expectations": expectations_chart(sectors),
        "confidence": confidence_chart(
            shared(confidence), confidence_title(confidence["PD38045AM"])
        ),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    monthly = [*sectors.values(), *sectors_12m.values(), *confidence.values()]
    date_readme(out, max(values[-1][0] for values in monthly))
    result = {
        "latest_quarter": private[-1][0],
        "private_growth_pct": {x: round(y, 2) for x, y in private[-8:]},
        "public_growth_pct": {x: round(y, 2) for x, y in public[-8:]},
        "quarters_at_10_pct_or_more_running": running(private, 10),
        "beat_2026_q2_since_2010": highest_since(private, "2026-Q2"),
        "share_of_gdp_pct_4q_mean": {
            x: round(y, 2) for x, y in trailing_mean(share, 4)[-1:]
        },
        "share_of_gdp_pct_4q_mean_peak": max(
            ((x, round(y, 2)) for x, y in trailing_mean(share, 4)), key=lambda t: t[1]
        ),
        "expectations_latest": {
            SECTORS[code]: [values[-1][0], round(values[-1][1], 1)]
            for code, values in sectors.items()
        },
        "expectations_12m_latest": {
            SECTORS_12M[code]: [values[-1][0], round(values[-1][1], 1)]
            for code, values in sectors_12m.items()
        },
        "confidence": {
            CONFIDENCE[code]: confidence_numbers(values)
            for code, values in confidence.items()
        },
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Chart Peru's private investment.")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    client = bcrp.BcrpClient()
    try:
        run(client, args.out)
    finally:
        client.close()
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
