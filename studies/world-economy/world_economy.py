"""Long rates and the dollar in 2026: inflation in the United States and the
euro area, 30-year government bond yields and the dollar against 26
currencies. Peru borrows in these markets and prices much of its trade in
dollars.

FRED republishes each US source the day it is released. The ECB publishes
euro area inflation at the start of each month.
"""

import argparse
import csv
import io
import json
import math
import sys
import time

from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING

import bcrp
import figures
import fred
import httpx2
import replication


if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

OUT = Path(__file__).parent
ECB = "https://data-api.ecb.europa.eu/service/data"
# Seconds between tries of an ECB request that failed with a server error.
PAUSES = (2, 5, 10, 0)
# Monthly price indices, not seasonally adjusted, as BLS reports the change
# on a year before.
US_CPI = {"CPIAUCNS": "All items", "CPILFENS": "Excluding food and energy"}
EA_CPI = {
    "HICP/M.U2.N.000000.4D0.ANR": "All items",
    "HICP/M.U2.N.XEF000.4D0.ANR": "Excluding energy, food, alcohol and tobacco",
}
# The Fed targets 2% on PCE prices and the ECB 2% on the HICP.
TARGET = 2.0
# The Fed's nominal broad dollar index against 26 currencies.
DOLLAR = "DTWEXBGS"
US_30Y = "DGS30"
# Euro area 30-year yield on the ECB's curve of AAA-rated central government
# bonds.
EA_30Y = "YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_30Y"

type Values = list[tuple[str, float]]


def ecb(http: httpx2.Client, key: str, first: str) -> Values:
    """An ECB data API series from `first`. The API answers HTML unless asked
    for CSV in the Accept header."""
    for pause in PAUSES:
        response = http.get(
            f"{ECB}/{key}",
            params={"startPeriod": first},
            headers={"Accept": "text/csv"},
        )
        if response.status_code < 500:
            break
        time.sleep(pause)
    response.raise_for_status()
    return [
        (row["TIME_PERIOD"], float(row["OBS_VALUE"]))
        for row in csv.DictReader(io.StringIO(response.text))
        if row["OBS_VALUE"]
    ]


def month(day: str) -> str:
    return day[:7]


def relabel(values: Values, period: Callable[[str], str]) -> Values:
    return [(period(x), y) for x, y in values]


def shared(series: Mapping[str, Values]) -> dict[str, Values]:
    """Each series cut to the periods every series has: a line chart's series
    share one x."""
    common = set.intersection(*({x for x, _ in v} for v in series.values()))
    return {k: [(x, y) for x, y in v if x in common] for k, v in series.items()}


def aligned(series: Mapping[str, Values]) -> dict[str, Values]:
    """Each series on every period any series has, NaN where it has none: a
    line chart's series share one x, and a month one source has not yet
    published stays on the chart as a gap."""
    periods = sorted(set().union(*({x for x, _ in v} for v in series.values())))
    return {
        k: [(x, dict(v).get(x, math.nan)) for x in periods] for k, v in series.items()
    }


def year_on_year(values: Values) -> Values:
    """Percent change on the same month a year before, for every month from a
    year after the first. A month without its index or the index of a year
    before is NaN, which a chart leaves as a gap: BLS collected no prices in
    October 2025, so October 2025 and October 2026 have no change."""
    level = dict(values)
    year, first = int(values[0][0][:4]) + 1, int(values[0][0][5:7])
    last = values[-1][0]
    result: Values = []
    for i in range(first - 1, 10_000):
        x = f"{year + i // 12}-{i % 12 + 1:02}"
        if x > last:
            break
        base = f"{year + i // 12 - 1}-{i % 12 + 1:02}"
        change = (
            (level[x] / level[base] - 1) * 100
            if x in level and base in level
            else math.nan
        )
        result.append((x, change))
    return result


def since(values: Values, first: str) -> Values:
    return [(x, y) for x, y in values if x >= first]


def known(values: Values) -> Values:
    return [(x, y) for x, y in values if not math.isnan(y)]


def points(values: Sequence[tuple[str, float]]) -> list[dict[str, object]]:
    return [{"x": x, "y": figures.y_value(y)} for x, y in values]


def latest(values: Values, n: int = 2) -> dict[str, object]:
    return {"period": values[-1][0], "value": round(values[-1][1], n)}


def peak(values: Values, n: int = 2) -> dict[str, object]:
    x, y = max(values, key=lambda t: t[1])
    return {"period": x, "value": round(y, n)}


def on_or_before(values: Values, day: str) -> float:
    return [y for x, y in values if x <= day][-1]


def rounded(values: Values, n: int = 1) -> dict[str, float | None]:
    return {x: None if math.isnan(y) else round(y, n) for x, y in values}


def date_readme(out: Path, day: str) -> None:
    """Set the README's `data` line to the first day of the newest month the
    inflation chart shows."""
    readme = out / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        stamp = date.fromisoformat(f"{day[:7]}-01")
        readme.write_text(replication.set_data_date(text, stamp), encoding="utf-8")


def inflation_chart(headline: Mapping[str, Values], year: int) -> dict[str, object]:
    us, ea = (known(since(v, f"{year}-01")) for v in headline.values())
    us_peak, ea_peak = max(us, key=lambda t: t[1]), max(ea, key=lambda t: t[1])
    lower, higher = sorted((us_peak[1], ea_peak[1]))
    title = (
        f"Inflation in the US and the euro area both rose to "
        f"{figures.times(lower / TARGET)} the 2% target in {year}"
        if lower >= 1.5 * TARGET
        else f"Inflation in the US and the euro area peaked no higher than "
        f"{higher:.1f}% in {year}"
    )
    return figures.chart(
        "line",
        figures.Style(
            title,
            "Consumer prices, all items, percent change on the same month a year "
            "before; the Fed and the ECB aim for 2%",
            f"{fred.SOURCE}; BLS; ECB Data Portal; Eurostat",
            "%",
            1,
        ),
        figures.Axis("month"),
        [{"label": k, "points": points(v)} for k, v in headline.items()],
        view="2024-01",
        references={"2% target": TARGET},
    )


def yields_chart(yields: Mapping[str, Values], year: int) -> dict[str, object]:
    """The US yield against its level at the end of last year, with the euro
    area's in grey for scale."""
    us = yields["United States"]
    start = on_or_before(us, f"{year - 1}-12-31")
    change = us[-1][1] - start
    title = (
        f"The US 30-year yield {'rose' if change >= 0 else 'fell'} "
        f"{abs(change):.2f} points in {year}"
    )
    return figures.chart(
        "line",
        figures.Style(
            title,
            "Thirty-year government bond yields, percent, daily: the US Treasury "
            "and, in grey, the euro area AAA curve",
            f"{fred.SOURCE}; ECB Data Portal",
            "%",
            2,
        ),
        figures.Axis("day"),
        [
            {"label": "United States", "points": points(us)},
            {
                "label": "Euro area, AAA",
                "points": points(yields["Euro area, AAA"]),
                "context": True,
            },
        ],
        view=f"{year}-01-01",
        references={f"US, end of {year - 1}": start},
    )


def dollar_chart(dollar: Values, year: int) -> dict[str, object]:
    start = on_or_before(dollar, f"{year - 1}-12-31")
    change = (dollar[-1][1] / start - 1) * 100
    title = (
        f"The dollar gained {change:.1f}% against 26 currencies in {year}"
        if change >= 0
        else f"The dollar lost {-change:.1f}% against 26 currencies in {year}"
    )
    return figures.chart(
        "line",
        figures.Style(
            title,
            "Federal Reserve nominal broad dollar index, January 2006 = 100, daily",
            f"{fred.SOURCE}; Federal Reserve Board",
            "",
            1,
        ),
        figures.Axis("day"),
        [{"label": "Broad dollar index", "points": points(dollar)}],
        view=f"{year}-01-01",
        references={f"End of {year - 1}": start},
    )


def run(http: httpx2.Client, out: Path, today: date) -> dict[str, object]:
    year = today.year
    last_year_end = f"{year - 1}-12-31"
    daily_first = f"{year - 2}-01-01"
    us_cpi = {
        name: since(
            year_on_year(relabel(fred.series(http, code, "2018-01-01"), month)),
            "2019-01",
        )
        for code, name in US_CPI.items()
    }
    ea_cpi = {name: ecb(http, key, "2019-01") for key, name in EA_CPI.items()}
    headline = aligned(
        {"United States": us_cpi["All items"], "Euro area": ea_cpi["All items"]}
    )
    yields = shared(
        {
            "United States": fred.series(http, US_30Y, daily_first),
            "Euro area, AAA": ecb(http, EA_30Y, daily_first),
        }
    )
    dollar = fred.series(http, DOLLAR, daily_first)
    charts = {
        "inflation": inflation_chart(headline, year),
        "yields": yields_chart(yields, year),
        "dollar": dollar_chart(dollar, year),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    date_readme(out, max(v[-1][0] for v in headline.values()))
    core = {
        "United States": us_cpi["Excluding food and energy"],
        "Euro area": ea_cpi["Excluding energy, food, alcohol and tobacco"],
    }
    numbers: dict[str, object] = {
        "inflation_pct": {
            k: rounded(since(v, f"{year - 1}-12")) for k, v in headline.items()
        },
        "inflation_peak_this_year_pct": {
            k: peak(known(since(v, f"{year}-01")), 1) for k, v in headline.items()
        },
        "core_inflation_pct": {
            k: rounded(since(v, f"{year - 1}-12")) for k, v in core.items()
        },
        "yields_30y_pct": {
            k: {
                "latest": latest(v),
                "end_of_last_year": round(on_or_before(v, last_year_end), 2),
                "peak_this_year": peak(since(v, f"{year}-01-01")),
            }
            for k, v in yields.items()
        },
        "broad_dollar": {
            "latest": latest(dollar),
            "end_of_last_year": round(on_or_before(dollar, last_year_end), 2),
            "peak_this_year": peak(since(dollar, f"{year}-01-01")),
        },
    }
    text = json.dumps(numbers, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return numbers


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Chart inflation, long rates and the dollar."
    )
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    http = httpx2.Client(
        timeout=120, follow_redirects=True, headers={"User-Agent": bcrp.USER_AGENT}
    )
    try:
        run(http, args.out, date.today())
    finally:
        http.close()
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
