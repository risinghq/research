"""Where Peru's growth stands now: spending against output, and what each part
of spending added to growth, from the BCRP's quarterly national accounts.

Output (GDP) equals what is spent in Peru, plus exports, minus imports. The
levels are in 2007 soles, a fixed base, so the parts add up to GDP and each
part's change, over last year's GDP, is its contribution to growth. Forecasts
for the year and the next are quoted from their sources.
"""

import argparse
import calendar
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
GDP_GROWTH = "PN02526AQ"
# Domestic demand, inventories included; PN02527AQ leaves them out.
DEMAND_GROWTH = "PN02517AQ"
GDP = "PN02538AQ"
# Levels in millions of 2007 soles. Imports carry a minus sign: they are
# spending in Peru that output in Peru did not supply.
PARTS = {
    "PN02529AQ": ("Private consumption", 1),
    "PN02530AQ": ("Public consumption", 1),
    "PN02533AQ": ("Private investment", 1),
    "PN02534AQ": ("Public investment", 1),
    "PN02535AQ": ("Inventories", 1),
    "PN02536AQ": ("Exports", 1),
    "PN02537AQ": ("Imports", -1),
}
IMPORTS = "Imports"
EXPORTS = "Exports"
FIRST = "2000-1"
# Growth forecasts, percent, by source and document: (this year, next year).
FORECASTS = {
    "Central bank, September": (3.2, 3.0),
    "IMF, October": (3.0, 2.9),
    "Finance ministry, November": (3.1, 3.4),
    "Analysts' survey, November": (3.0, 3.0),
    "NowForecasting, December": (3.2, 2.3),
}
FORECAST_YEARS = (2026, 2027)


def points(values: Sequence[tuple[str, float]]) -> list[dict[str, object]]:
    return [{"x": x, "y": figures.y_value(y)} for x, y in values]


def year_to_date(levels: Sequence[tuple[str, float]]) -> tuple[list[str], list[str]]:
    """The quarters of the last year in `levels` and the same quarters a year
    before, as `YYYY-Qn`."""
    year = levels[-1][0][:4]
    now = [x for x, _ in levels if x.startswith(year)]
    before = [f"{int(year) - 1}{x[4:]}" for x in now]
    return now, before


def total(levels: Sequence[tuple[str, float]], quarters: Sequence[str]) -> float:
    by_quarter = dict(levels)
    return sum(by_quarter[q] for q in quarters)


def contributions(
    gdp: Sequence[tuple[str, float]],
    parts: Mapping[str, Sequence[tuple[str, float]]],
) -> dict[str, float]:
    """Each part's change over the year to date, in points of last year's GDP
    for the same quarters."""
    now, before = year_to_date(gdp)
    base = total(gdp, before)
    return {
        PARTS[code][0]: PARTS[code][1]
        * (total(levels, now) - total(levels, before))
        / base
        * 100
        for code, levels in parts.items()
    }


def growth(levels: Sequence[tuple[str, float]]) -> float:
    now, before = year_to_date(levels)
    return (total(levels, now) / total(levels, before) - 1) * 100


def gaps(
    demand: Sequence[tuple[str, float]], gdp: Sequence[tuple[str, float]]
) -> list[tuple[str, float]]:
    """Spending growth minus output growth, by quarter, in points."""
    output = dict(gdp)
    return [(x, y - output[x]) for x, y in demand if x in output]


def running(values: Sequence[tuple[str, float]]) -> int:
    """How many quarters in a row, up to the last, were above zero."""
    count = 0
    for _, y in reversed(values):
        if y <= 0:
            break
        count += 1
    return count


def leak(parts: Mapping[str, float]) -> float:
    """The share of the rise in spending in Peru that imports supplied, in
    percent."""
    spending = sum(v for k, v in parts.items() if k not in (IMPORTS, EXPORTS))
    return -parts[IMPORTS] / spending * 100


def demand_chart(
    demand: Sequence[tuple[str, float]], gdp: Sequence[tuple[str, float]]
) -> dict[str, object]:
    streak = running(gaps(demand, gdp))
    return figures.chart(
        "line",
        figures.Style(
            f"Spending in Peru has outgrown its output for {streak} quarters",
            "Real growth on the same quarter a year before, percent: spending "
            "in Peru (domestic demand) and output (GDP)",
            SOURCE,
            "%",
            1,
        ),
        figures.Axis("quarter"),
        [
            {"label": "Spending in Peru", "points": points(demand)},
            {"label": "Output", "points": points(gdp)},
        ],
        view="2022-Q1",
    )


def contributions_chart(parts: Mapping[str, float], quarters: str) -> dict[str, object]:
    ordered = sorted(parts.items(), key=lambda t: t[1], reverse=True)
    return figures.chart(
        "bars",
        figures.Style(
            f"Imports met {leak(parts):.0f}% of the rise in spending",
            f"What each part of spending added to output growth, {quarters} "
            "against the same quarters a year before, percentage points",
            SOURCE,
            unit=" pts",
            decimals=1,
        ),
        figures.Axis("category"),
        [{"label": "Points of growth", "points": points(ordered)}],
    )


def forecasts_chart() -> dict[str, object]:
    this, after = FORECAST_YEARS
    return figures.chart(
        "bars",
        figures.Style(
            f"Forecasters agree on {this} and split on {after}",
            f"Forecasts of Peru's growth in {this} and {after}, percent, by "
            "source and month of publication in 2026",
            "BCRP, IMF, MEF, NowForecasting",
            unit="%",
            decimals=1,
        ),
        figures.Axis("category"),
        [
            {
                "label": str(after),
                "points": points([(k, v[1]) for k, v in FORECASTS.items()]),
            }
        ],
        compare={
            "label": str(this),
            "points": points([(k, v[0]) for k, v in FORECASTS.items()]),
        },
    )


def quarters_label(quarters: Sequence[str]) -> str:
    """The months the quarters span, as "January to September 2026"."""
    first, last = quarters[0], quarters[-1]
    start = calendar.month_name[int(first[-1]) * 3 - 2]
    return f"{start} to {figures.quarter_label(last)}"


def date_readme(out: Path, quarter: str) -> None:
    readme = out / "README.md"
    if readme.exists():
        day = replication.period_end(quarter)
        text = readme.read_text(encoding="utf-8")
        readme.write_text(replication.set_data_date(text, day), encoding="utf-8")


def run(client: bcrp.BcrpClient, out: Path) -> dict[str, object]:
    last = "2030-4"
    gdp_growth = client.periods(GDP_GROWTH, FIRST, last)
    demand_growth = client.periods(DEMAND_GROWTH, FIRST, last)
    gdp = client.periods(GDP, FIRST, last)
    parts = {code: client.periods(code, FIRST, last) for code in PARTS}
    added = contributions(gdp, parts)
    now, _ = year_to_date(gdp)
    gap = gaps(demand_growth, gdp_growth)
    charts = {
        "demand": demand_chart(demand_growth, gdp_growth),
        "contributions": contributions_chart(added, quarters_label(now)),
        "forecasts": forecasts_chart(),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    date_readme(out, gdp[-1][0])
    demand_levels = [
        (
            x,
            sum(
                dict(parts[c])[x]
                for c in PARTS
                if PARTS[c][0] not in (IMPORTS, EXPORTS)
            ),
        )
        for x, _ in gdp
    ]
    mean_gap = sum(y for x, y in gap if x in now) / len(now)
    result = {
        "latest_quarter": gdp[-1][0],
        "year_to_date": now,
        "gdp_growth_ytd_pct": round(growth(gdp), 2),
        "spending_growth_ytd_pct": round(growth(demand_levels), 2),
        "part_growth_ytd_pct": {
            PARTS[code][0]: round(growth(levels), 2)
            for code, levels in parts.items()
            if PARTS[code][0] != "Inventories"
        },
        "contributions_ytd_pts": {k: round(v, 2) for k, v in added.items()},
        "contributions_sum_pts": round(sum(added.values()), 2),
        "imports_share_of_spending_rise_pct": round(leak(added), 1),
        "gdp_growth_pct": {x: round(y, 2) for x, y in gdp_growth[-8:]},
        "spending_growth_pct": {x: round(y, 2) for x, y in demand_growth[-8:]},
        "quarters_spending_above_output": running(gap),
        "gap_ytd_mean_pts": round(mean_gap, 2),
        "quarters_since_2000_with_wider_gap": [
            x for x, y in gap if x not in now and y >= mean_gap
        ],
        "forecasts_pct": {
            k: dict(zip(map(str, FORECAST_YEARS), v, strict=True))
            for k, v in FORECASTS.items()
        },
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Chart where Peru's growth stands.")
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
