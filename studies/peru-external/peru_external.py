"""Peru's external accounts and metal prices in 2026: BCRP's series on copper
and gold, the terms of trade, the balance of payments, the central bank's
reserves and the country's external assets and liabilities, with the CFTC's
count of speculators' copper futures. The charts reproduce the external charts
of BBVA Research's "Situación Perú" of December 2026 from public sources;
BBVA's forecasts are not reproduced.

BCRP publishes the balance of payments about seven weeks after a quarter ends,
and the monthly trade balance about six weeks after a month ends.
"""

import argparse
import json
import sys

from datetime import date, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import bcrp
import figures
import httpx2
import replication


if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

OUT = Path(__file__).parent
BCRP = "BCRP, BCRPData"
# US cents per pound and US dollars per troy ounce, London Metal Exchange and
# London fixing, as BCRP republishes them each day.
COPPER = "PD04701XD"
GOLD = "PD04704XD"
TERMS = "PN38923BM"
TRADE = "PN38723BM"
RESERVES = "PN01051MM"
# The current account and goods exports, in US dollar millions and as a
# percent of the quarter's GDP. Exports never come near zero, so their ratio
# gives the quarter's GDP in dollars.
CURRENT = "PN38975BQ"
EXPORTS = "PN38977BQ"
EXPORTS_GDP = "PN39004BQ"
RESERVES_GDP = "PN39331BQ"
ASSETS_GDP = "PN39330BQ"
LIABILITIES_GDP = "PN39334BQ"
NET_GDP = "PN39350BQ"
CFTC = "https://publicreporting.cftc.gov/resource/6dca-aqww.json"
CFTC_SOURCE = "CFTC, Commitments of Traders, futures only"
# COMEX copper grade #1 in the CFTC's legacy report.
CFTC_COPPER = "085692"

type Values = list[tuple[str, float]]
type Daily = list[tuple[date, float]]


def rolling_sum(values: Sequence[tuple[str, float]], n: int) -> Values:
    """The sum of each run of `n` periods, for the periods that close one."""
    return [
        (values[i][0], sum(y for _, y in values[i - n + 1 : i + 1]))
        for i in range(n - 1, len(values))
    ]


def current_account(dollars: Values, exports: Values, exports_share: Values) -> Values:
    """The current account over four quarters as a percent of GDP over the same
    quarters. A quarter's GDP is its exports divided by their share of GDP."""
    share = dict(exports_share)
    gdp = [(x, y * 100 / share[x]) for x, y in exports if x in share]
    total = dict(rolling_sum(gdp, 4))
    return [(x, y * 100 / total[x]) for x, y in rolling_sum(dollars, 4) if x in total]


def on_or_before(daily: Daily, day: date) -> tuple[date, float]:
    """The last value published on or before `day`."""
    return [v for v in daily if v[0] <= day][-1]


def changes(daily: Daily) -> dict[str, object]:
    """The latest value and its percent change on a month before, the end of
    last year and a year before."""
    day, now = daily[-1]
    since = {
        "month": day - timedelta(days=30),
        "year_to_date": date(day.year - 1, 12, 31),
        "year": day - timedelta(days=365),
    }
    result: dict[str, object] = {"date": day.isoformat(), "value": round(now, 2)}
    for name, when in since.items():
        result[f"{name}_pct"] = round((now / on_or_before(daily, when)[1] - 1) * 100, 1)
    return result


def cftc_net(http: httpx2.Client, first: date) -> Daily:
    """Speculators' net long copper futures each week: non-commercial long
    contracts less short ones."""
    response = http.get(
        CFTC,
        params={
            "$select": "report_date_as_yyyy_mm_dd,noncomm_positions_long_all,"
            "noncomm_positions_short_all",
            "$where": f"cftc_contract_market_code='{CFTC_COPPER}' "
            f"AND report_date_as_yyyy_mm_dd >= '{first.isoformat()}'",
            "$order": "report_date_as_yyyy_mm_dd",
            "$limit": "5000",
        },
    )
    response.raise_for_status()
    return [
        (
            date.fromisoformat(row["report_date_as_yyyy_mm_dd"][:10]),
            float(row["noncomm_positions_long_all"])
            - float(row["noncomm_positions_short_all"]),
        )
        for row in response.json()
    ]


def scaled[X](
    values: Sequence[tuple[X, float]], factor: float
) -> list[tuple[X, float]]:
    return [(x, y * factor) for x, y in values]


def since(values: Sequence[tuple[str, float]], first: str) -> Values:
    return [(x, y) for x, y in values if x >= first]


def points(values: Sequence[tuple[object, float]]) -> list[dict[str, object]]:
    return [{"x": str(x), "y": figures.y_value(y)} for x, y in values]


def chart(
    kind: str,
    style: figures.Style,
    series: Mapping[str, Sequence[tuple[object, float]]],
    *,
    axis: str,
    view: str | None = None,
) -> dict[str, object]:
    return figures.chart(
        kind,  # type: ignore[arg-type]
        style,
        figures.Axis(axis),  # type: ignore[arg-type]
        [{"label": label, "points": points(v)} for label, v in series.items()],
        view=view,
    )


def date_readme(out: Path, month: str) -> None:
    readme = out / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        stamp = date.fromisoformat(f"{month}-01")
        readme.write_text(replication.set_data_date(text, stamp), encoding="utf-8")


def rounded(values: Sequence[tuple[str, float]], n: int = 1) -> dict[str, float]:
    return {x: round(y, n) for x, y in values}


def yearly_mean(monthly: Values) -> Values:
    """The mean of each calendar year's months."""
    years: dict[str, list[float]] = {}
    for x, y in monthly:
        years.setdefault(x[:4], []).append(y)
    return [(year, sum(v) / len(v)) for year, v in years.items()]


def run(
    client: bcrp.BcrpClient, http: httpx2.Client, out: Path, today: date
) -> dict[str, object]:
    def monthly(code: str, first: str = "2006-1") -> Values:
        return client.periods(code, first, f"{today.year}-12")

    def quarterly(code: str, first: str = "2009-1") -> Values:
        return client.periods(code, first, f"{today.year}-4")

    first_day = date(today.year - 2, 1, 1)
    copper = scaled(client.series(COPPER, first_day, today), 0.01)
    gold = client.series(GOLD, first_day, today)
    positions = cftc_net(http, first_day)
    terms = monthly(TERMS)
    trade = scaled(rolling_sum(monthly(TRADE), 12), 0.001)
    reserves = scaled(monthly(RESERVES, "2010-1"), 0.001)
    current = current_account(
        quarterly(CURRENT), quarterly(EXPORTS), quarterly(EXPORTS_GDP)
    )
    position = {
        "Assets": quarterly(ASSETS_GDP),
        "Liabilities": quarterly(LIABILITIES_GDP),
        "Net position": quarterly(NET_GDP),
    }
    reserves_gdp = quarterly(RESERVES_GDP)
    charts = {
        "copper": chart(
            "line",
            figures.Style(
                "The price of copper",
                "US dollars per pound, London Metal Exchange, daily",
                BCRP,
                "$",
                2,
            ),
            {"Copper": copper},
            axis="day",
        ),
        "copper-positions": chart(
            "line",
            figures.Style(
                "Speculators' bets on copper",
                "Non-commercial traders' long less short COMEX copper futures, "
                "contracts, weekly",
                CFTC_SOURCE,
                "contracts",
            ),
            {"Net long contracts": positions},
            axis="day",
        ),
        "gold": chart(
            "line",
            figures.Style(
                "The price of gold",
                "US dollars per troy ounce, London, daily",
                BCRP,
                "$",
            ),
            {"Gold": gold},
            axis="day",
        ),
        "terms-of-trade": chart(
            "line",
            figures.Style(
                "Peru's terms of trade",
                "Export prices over import prices, index 2007 = 100, monthly",
                BCRP,
                "",
                1,
            ),
            {"Terms of trade": since(terms, "2007-01")},
            axis="month",
            view="2015-01",
        ),
        "current-account": chart(
            "columns",
            figures.Style(
                "Peru's current account",
                "Balance over the last four quarters, percent of GDP",
                BCRP,
                "%",
                1,
            ),
            {"Current account": since(current, "2012-Q1")},
            axis="quarter",
        ),
        "trade-balance": chart(
            "line",
            figures.Style(
                "Peru's trade balance",
                "Goods exports less imports over the last twelve months, "
                "US dollar billions",
                BCRP,
                "$",
                1,
            ),
            {"Trade balance": since(trade, "2010-01")},
            axis="month",
            view="2019-01",
        ),
        "reserves": chart(
            "line",
            figures.Style(
                "BCRP's net international reserves",
                "US dollar billions at the end of each month",
                BCRP,
                "$",
                1,
            ),
            {"Net international reserves": reserves},
            axis="month",
        ),
        "external-position": chart(
            "line",
            figures.Style(
                "Peru's external assets and liabilities",
                "Stock at the end of each quarter, percent of GDP over the last "
                "four quarters",
                BCRP,
                "%",
            ),
            position,
            axis="quarter",
        ),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    latest_month = terms[-1][0]
    date_readme(out, max(latest_month, trade[-1][0], reserves[-1][0]))
    gold_peak = max(gold, key=lambda v: v[1])
    copper_peak = max(copper, key=lambda v: v[1])
    result: dict[str, object] = {
        "copper": changes(copper),
        "copper_peak": (copper_peak[0].isoformat(), round(copper_peak[1], 2)),
        "gold": changes(gold),
        "gold_peak": (gold_peak[0].isoformat(), round(gold_peak[1])),
        "gold_from_peak_pct": round((gold[-1][1] / gold_peak[1] - 1) * 100, 1),
        "copper_net_long_contracts": {
            d.isoformat(): round(y) for d, y in positions[-6:]
        },
        "terms_of_trade": rounded(since(terms, f"{today.year - 1}-01")),
        "terms_of_trade_yearly": rounded(since(yearly_mean(terms), "2007")),
        "trade_balance_12m_usd_bn": rounded(since(trade, f"{today.year - 1}-01")),
        "current_account_4q_pct_gdp": rounded(since(current, "2019-Q4"), 2),
        "reserves_usd_bn": rounded(since(reserves, f"{today.year - 1}-01")),
        "reserves_pct_gdp": rounded(since(reserves_gdp, "2019-Q4")),
        "external_position_pct_gdp": {
            k: rounded(since(v, "2019-Q4")) for k, v in position.items()
        },
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Chart Peru's external accounts and metal prices."
    )
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    client = bcrp.BcrpClient()
    http = httpx2.Client(
        timeout=120, follow_redirects=True, headers={"User-Agent": bcrp.USER_AGENT}
    )
    try:
        run(client, http, args.out, date.today())
    finally:
        client.close()
        http.close()
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
