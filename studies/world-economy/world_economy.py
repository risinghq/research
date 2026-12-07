"""The world economy Peru faces at the end of 2026: oil and diesel prices, the
US tariff rate, US investment in computers and software, growth, unemployment
and inflation in the United States and the euro area, and the markets'
volatility, the dollar, US stocks and long-term yields. The charts reproduce
the global charts of BBVA Research's "Situación Perú" of December 2026 from
public sources; BBVA's forecasts are not reproduced.

FRED republishes each US source the day it is released. The ECB publishes
euro area inflation at the start of each month and unemployment a month later;
Eurostat publishes GDP about six weeks after each quarter.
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
import httpx2
import replication


if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

OUT = Path(__file__).parent
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv"
ECB = "https://data-api.ecb.europa.eu/service/data"
EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"
FRED_SOURCE = "FRED, Federal Reserve Bank of St. Louis"
# Seconds between tries of a request that failed in a way a retry can pass;
# the last try is not followed by a pause.
PAUSES = (2, 5, 10, 20, 0)
# Daily, dollars: Brent crude per barrel, and New York Harbor ultra-low-sulfur
# diesel per gallon. A barrel holds 42 gallons.
BRENT = "DCOILBRENTEU"
DIESEL = "DDFUELNYH"
GALLONS_PER_BARREL = 42
# Quarterly, billions of dollars at an annual rate: customs duties the federal
# government collects, and imports of goods.
DUTIES = "B235RC1Q027SBEA"
GOODS_IMPORTS = "A255RC1Q027SBEA"
# Quarterly, percentage points of annualized real GDP growth.
AI_INVESTMENT = {
    "Y034RY2Q224SBEA": "Information processing equipment",
    "B985RY2Q224SBEA": "Software",
}
US_GDP = "GDPC1"
US_UNEMPLOYMENT = "UNRATE"
# Monthly price indices, not seasonally adjusted, as BLS reports the change
# on a year before.
US_CPI = {
    "CPIAUCNS": "All items",
    "CPILFENS": "Excluding food and energy",
    "CUUR0000SAS": "Services",
}
VIX = "VIXCLS"
# The Fed's nominal broad dollar index against 26 currencies.
DOLLAR = "DTWEXBGS"
STOCKS = {"SP500": "S&P 500", "NASDAQCOM": "Nasdaq Composite"}
# BBVA's base day for the stock indices.
STOCKS_BASE = "2026-02-27"
US_30Y = "DGS30"
# Euro area 30-year yield on the ECB's curve of AAA-rated central government
# bonds.
EA_30Y = "YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_30Y"
EA_CPI = {
    "HICP/M.U2.N.000000.4D0.ANR": "All items",
    "HICP/M.U2.N.XEF000.4D0.ANR": "Excluding energy, food, alcohol and tobacco",
    "HICP/M.U2.N.SERV00.4D0.ANR": "Services",
}
EA_UNEMPLOYMENT = "LFSI/M.I9.S.UNEHRT.TOTAL0.15_74.T"
# Euro area GDP in volume, seasonally and calendar adjusted, percent change on
# the quarter before.
EA_GDP = (
    "namq_10_gdp?geo=EA20&unit=CLV_PCH_PRE&s_adj=SCA&na_item=B1GQ"
    "&sinceTimePeriod={first}"
)

type Values = list[tuple[str, float]]


def get(
    http: httpx2.Client,
    url: str,
    *,
    transient: frozenset[int] = frozenset(),
    **kwargs: object,
) -> httpx2.Response:
    """`url`'s answer, retrying a server error or a status in `transient` with
    growing pauses."""
    for pause in PAUSES:
        response = http.get(url, **kwargs)  # type: ignore[arg-type]
        if response.status_code < 500 and response.status_code not in transient:
            break
        time.sleep(pause)
    response.raise_for_status()
    return response


def fred(http: httpx2.Client, code: str, first: str) -> Values:
    """A FRED series from `first`, dated as FRED dates it. FRED writes a day
    with no value, such as a market holiday, as `.` or an empty field.

    After a few quick requests FRED answers a valid series with 404 for some
    seconds, so a 404 is retried."""
    params = {"id": code, "cosd": first}
    response = get(http, FRED, transient=frozenset({404}), params=params)
    rows = csv.reader(io.StringIO(response.text))
    next(rows)
    return [(day, float(value)) for day, value in rows if value not in {"", "."}]


def ecb(http: httpx2.Client, key: str, first: str) -> Values:
    """An ECB data API series from `first`. The API answers HTML unless asked
    for CSV in the Accept header."""
    response = get(
        http,
        f"{ECB}/{key}",
        params={"startPeriod": first},
        headers={"Accept": "text/csv"},
    )
    return [
        (row["TIME_PERIOD"], float(row["OBS_VALUE"]))
        for row in csv.DictReader(io.StringIO(response.text))
        if row["OBS_VALUE"]
    ]


def eurostat(http: httpx2.Client, query: str) -> Values:
    """A one-series Eurostat JSON-stat answer as `(period, value)`; `value`
    is keyed by the period's position and omits periods with no value."""
    body = get(http, f"{EUROSTAT}/{query}").json()
    index = body["dimension"]["time"]["category"]["index"]
    values = body["value"]
    return [
        (period, float(values[str(i)]))
        for period, i in sorted(index.items(), key=lambda t: t[1])
        if str(i) in values
    ]


def month(day: str) -> str:
    return day[:7]


def quarter(day: str) -> str:
    return f"{day[:4]}-Q{(int(day[5:7]) - 1) // 3 + 1}"


def relabel(values: Values, period: Callable[[str], str]) -> Values:
    return [(period(x), y) for x, y in values]


def shared(series: Mapping[str, Values]) -> dict[str, Values]:
    """Each series cut to the periods every series has: a line chart's series
    share one x."""
    common = set.intersection(*({x for x, _ in v} for v in series.values()))
    return {k: [(x, y) for x, y in v if x in common] for k, v in series.items()}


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


def growth(values: Values) -> Values:
    """Percent change on the period before."""
    return [
        (x, (y / values[i - 1][1] - 1) * 100) for i, (x, y) in enumerate(values) if i
    ]


def rebased(values: Values, base: str) -> Values:
    level = dict(values)[base]
    return [(x, y * 100 / level) for x, y in values]


def ratio(part: Values, whole: Values) -> Values:
    total = dict(whole)
    return [(x, y * 100 / total[x]) for x, y in part if total.get(x)]


def since(values: Values, first: str) -> Values:
    return [(x, y) for x, y in values if x >= first]


def points(values: Sequence[tuple[str, float]]) -> list[dict[str, object]]:
    return [{"x": x, "y": figures.y_value(y)} for x, y in values]


def monthly_chart(
    kind: figures.Kind,
    style: figures.Style,
    series: Mapping[str, Values],
    *,
    view: str | None = None,
) -> dict[str, object]:
    return figures.chart(
        kind,
        style,
        figures.Axis("month"),
        [{"label": label, "points": points(v)} for label, v in series.items()],
        view=view,
    )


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
    """Set the README's `data` line to the first day of the newest month any
    monthly or quarterly chart shows."""
    readme = out / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        stamp = date.fromisoformat(f"{day[:7]}-01")
        readme.write_text(replication.set_data_date(text, stamp), encoding="utf-8")


def run(http: httpx2.Client, out: Path, today: date) -> dict[str, object]:
    daily_first = f"{today.year - 2}-01-01"
    brent = fred(http, BRENT, daily_first)
    diesel = [(x, y * GALLONS_PER_BARREL) for x, y in fred(http, DIESEL, daily_first)]
    energy = shared({"Brent crude": brent, "New York Harbor diesel": diesel})
    tariff = ratio(
        fred(http, DUTIES, "2015-01-01"), fred(http, GOODS_IMPORTS, "2015-01-01")
    )
    tariff = relabel(tariff, quarter)
    ai = {
        name: relabel(fred(http, code, "2019-01-01"), quarter)
        for code, name in AI_INVESTMENT.items()
    }
    us_gdp = relabel(growth(fred(http, US_GDP, "2018-10-01")), quarter)
    ea_gdp = eurostat(http, EA_GDP.format(first="2019-Q1"))
    gdp = shared({"United States": us_gdp, "Euro area": ea_gdp})
    unemployment = shared(
        {
            "United States": relabel(fred(http, US_UNEMPLOYMENT, "2019-01-01"), month),
            "Euro area": ecb(http, EA_UNEMPLOYMENT, "2019-01"),
        }
    )
    us_cpi = shared(
        {
            name: since(
                year_on_year(relabel(fred(http, code, "2018-01-01"), month)), "2019-01"
            )
            for code, name in US_CPI.items()
        }
    )
    ea_cpi = shared({name: ecb(http, key, "2019-01") for key, name in EA_CPI.items()})
    vix = fred(http, VIX, daily_first)
    dollar = fred(http, DOLLAR, daily_first)
    stocks_first = f"{today.year}-01-01"
    stocks = shared(
        {name: fred(http, code, stocks_first) for code, name in STOCKS.items()}
    )
    stocks = {name: rebased(v, STOCKS_BASE) for name, v in stocks.items()}
    yields = shared(
        {
            "United States": fred(http, US_30Y, daily_first),
            "Euro area, AAA": ecb(http, EA_30Y, daily_first),
        }
    )
    year_start = f"{today.year}-01-01"
    charts = {
        "energy": figures.chart(
            "line",
            figures.Style(
                "Oil and diesel prices",
                "Brent crude and New York Harbor ultra-low-sulfur diesel, dollars "
                "per barrel, daily",
                f"{FRED_SOURCE}; EIA",
                "$",
                1,
            ),
            figures.Axis("day"),
            [{"label": k, "points": points(v)} for k, v in energy.items()],
            view=year_start,
        ),
        "tariff": figures.chart(
            "line",
            figures.Style(
                "The US effective tariff rate",
                "Customs duties as a percent of goods imports, quarterly",
                f"{FRED_SOURCE}; BEA",
                "%",
                1,
            ),
            figures.Axis("quarter"),
            [{"label": "Effective tariff rate", "points": points(tariff)}],
        ),
        "ai-investment": figures.chart(
            "columns",
            figures.Style(
                "US investment in computers and software",
                "Contribution to annualized real GDP growth, percentage points, "
                "quarterly",
                f"{FRED_SOURCE}; BEA",
                " pp",
                2,
            ),
            figures.Axis("quarter"),
            [{"label": k, "points": points(v)} for k, v in shared(ai).items()],
            view="2023-Q1",
        ),
        "gdp": figures.chart(
            "columns",
            figures.Style(
                "GDP growth in the United States and the euro area",
                "Real GDP, seasonally adjusted, percent change on the quarter "
                "before, not annualized",
                f"{FRED_SOURCE}; BEA; Eurostat",
                "%",
                1,
            ),
            figures.Axis("quarter"),
            [{"label": k, "points": points(v)} for k, v in gdp.items()],
            view="2023-Q1",
        ),
        "unemployment": monthly_chart(
            "line",
            figures.Style(
                "Unemployment in the United States and the euro area",
                "Percent of the labor force, seasonally adjusted, monthly",
                f"{FRED_SOURCE}; BLS; ECB",
                "%",
                1,
            ),
            unemployment,
        ),
        "us-inflation": monthly_chart(
            "line",
            figures.Style(
                "US inflation",
                "Consumer price index, percent change on the same month a year before",
                f"{FRED_SOURCE}; BLS",
                "%",
                1,
            ),
            us_cpi,
        ),
        "euro-inflation": monthly_chart(
            "line",
            figures.Style(
                "Euro area inflation",
                "Harmonised index of consumer prices, percent change on the same "
                "month a year before",
                "ECB Data Portal; Eurostat",
                "%",
                1,
            ),
            ea_cpi,
        ),
        "vix": figures.chart(
            "line",
            figures.Style(
                "Volatility of US stocks",
                "CBOE Volatility Index (VIX), daily close",
                f"{FRED_SOURCE}; CBOE",
            ),
            figures.Axis("day"),
            [{"label": "VIX", "points": points(vix)}],
            view=year_start,
        ),
        "dollar": figures.chart(
            "line",
            figures.Style(
                "The dollar against 26 currencies",
                "Federal Reserve nominal broad dollar index, January 2006 = 100, daily",
                f"{FRED_SOURCE}; Federal Reserve Board",
                "",
                1,
            ),
            figures.Axis("day"),
            [{"label": "Broad dollar index", "points": points(dollar)}],
            view=year_start,
        ),
        "stocks": figures.chart(
            "line",
            figures.Style(
                "US stock indices",
                "Daily close, 27 February 2026 = 100",
                f"{FRED_SOURCE}; S&P Dow Jones Indices; Nasdaq",
                "",
                1,
            ),
            figures.Axis("day"),
            [{"label": k, "points": points(v)} for k, v in stocks.items()],
        ),
        "yields": figures.chart(
            "line",
            figures.Style(
                "Thirty-year government bond yields",
                "US Treasury constant maturity and the euro area AAA curve, "
                "percent, daily",
                f"{FRED_SOURCE}; ECB",
                "%",
                2,
            ),
            figures.Axis("day"),
            [{"label": k, "points": points(v)} for k, v in yields.items()],
            view=year_start,
        ),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    monthly = [*unemployment.values(), *us_cpi.values(), *ea_cpi.values()]
    date_readme(out, max(v[-1][0] for v in monthly))
    last_year_end = f"{today.year - 1}-12-31"
    numbers: dict[str, object] = {
        "brent_usd": {
            "latest": latest(brent),
            "peak_this_year": peak(since(brent, year_start)),
            "end_of_last_year": round(on_or_before(brent, last_year_end), 2),
            "stocks_base_day": round(on_or_before(brent, STOCKS_BASE), 2),
        },
        "diesel_usd_per_barrel": {
            "latest": latest(diesel),
            "peak_this_year": peak(since(diesel, year_start)),
            "stocks_base_day": round(on_or_before(diesel, STOCKS_BASE), 2),
        },
        "tariff_rate_pct": rounded(since(tariff, "2024-Q1"), 2),
        "ai_contribution_pp": {
            k: rounded(since(v, "2025-Q1"), 2) for k, v in ai.items()
        },
        "gdp_growth_pct": {k: rounded(since(v, "2025-Q1"), 2) for k, v in gdp.items()},
        "unemployment_pct": {
            k: {**latest(v, 1), "low": min(round(y, 1) for x, y in since(v, "2022-01"))}
            for k, v in unemployment.items()
        },
        "us_inflation_pct": {
            k: rounded(since(v, "2025-10")) for k, v in us_cpi.items()
        },
        "euro_inflation_pct": {
            k: rounded(since(v, "2025-10")) for k, v in ea_cpi.items()
        },
        "vix": {
            "latest": latest(vix),
            "peak_this_year": peak(since(vix, year_start)),
            "end_of_last_year": round(on_or_before(vix, last_year_end), 2),
        },
        "broad_dollar": {
            "latest": latest(dollar),
            "end_of_last_year": round(on_or_before(dollar, last_year_end), 2),
            "peak_this_year": peak(since(dollar, year_start)),
        },
        "stocks_rebased": {
            k: {
                "latest": latest(v, 1),
                "low": {
                    "period": min(v, key=lambda t: t[1])[0],
                    "value": round(min(y for _, y in v), 1),
                },
            }
            for k, v in stocks.items()
        },
        "yields_30y_pct": {
            k: {
                "latest": latest(v),
                "end_of_last_year": round(on_or_before(v, last_year_end), 2),
            }
            for k, v in yields.items()
        },
    }
    text = json.dumps(numbers, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return numbers


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Chart the world economy Peru faces.")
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
