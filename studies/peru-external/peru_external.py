"""Peru's external accounts in 2026: the price of copper and speculators'
copper futures, the terms of trade, the current account, the central bank's
reserves and the country's external assets and liabilities, from BCRP's series
and the CFTC's futures reports.

BCRP publishes the balance of payments about seven weeks after a quarter ends,
and the terms of trade about six weeks after a month ends.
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
# US cents per pound on the London Metal Exchange, as BCRP republishes it each
# day.
COPPER = "PD04701XD"
TERMS = "PN38923BM"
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
    marks: Sequence[Mapping[str, object]] = (),
) -> dict[str, object]:
    return figures.chart(
        kind,  # type: ignore[arg-type]
        style,
        figures.Axis(axis),  # type: ignore[arg-type]
        [{"label": label, "points": points(v)} for label, v in series.items()],
        view=view,
        marks=marks,
    )


def year_peak(daily: Daily) -> tuple[date, float]:
    """The highest value in the year of the latest day."""
    year = daily[-1][0].year
    return max((v for v in daily if v[0].year == year), key=lambda v: v[1])


def copper_title(copper: Daily) -> str:
    """The latest price against the year's peak."""
    day, now = copper[-1]
    peak_day, peak = year_peak(copper)
    title = f"Copper traded at ${now:.2f} a pound on {figures.day_label(day)}"
    if peak <= now:
        return f"{title}, its highest in {day.year}"
    return (
        f"{title}, {(1 - now / peak) * 100:.1f}% below its peak of ${peak:.2f} on "
        f"{figures.day_label(peak_day, year=False)}"
    )


def positions_title(positions: Daily) -> str:
    """The latest net position against the year's largest."""
    day, now = positions[-1]
    peak_day, peak = year_peak(positions)
    on = figures.day_label(day, year=False)
    if peak <= now:
        return f"Speculators held {now:,.0f} net long copper futures on {on}, their most in {day.year}"
    to = f"{now:,.0f} on {on}" if now >= 0 else f"a net short of {-now:,.0f} on {on}"
    return (
        f"Speculators cut their net long copper futures from {peak:,.0f} on "
        f"{figures.day_label(peak_day, year=False)} to {to}"
    )


def terms_title(terms: Values) -> str:
    month, now = terms[-1]
    peak_month, peak = max(terms, key=lambda v: v[1])
    if peak <= now:
        return (
            f"Peru's terms of trade reached {now:.1f} in {figures.month_label(month)}, "
            f"their highest since at least {terms[0][0][:4]}"
        )
    return (
        f"Peru's terms of trade were {now:.1f} in {figures.month_label(month)}, "
        f"down from a peak of {peak:.1f} in {figures.month_label(peak_month)}"
    )


def current_title(current: Values) -> str:
    """The latest four-quarter balance against the largest of the last two
    years."""
    quarter, now = current[-1]
    noun = "surplus" if now >= 0 else "deficit"
    title = (
        f"Peru's current account {noun} was {abs(now):.2f}% of GDP in the four "
        f"quarters to {figures.quarter_label(quarter)}"
    )
    peak_quarter, peak = max(current[-8:], key=lambda v: v[1])
    if now >= 0 and peak > now:
        return (
            f"{title}, down from {peak:.2f}% in {figures.quarter_label(peak_quarter)}"
        )
    return title


def reserves_title(reserves: Values) -> str:
    month, now = reserves[-1]
    peak_month, peak = max(reserves, key=lambda v: v[1])
    title = (
        f"BCRP's net international reserves were ${now:.1f} billion at the end of "
        f"{figures.month_label(month)}"
    )
    if peak <= now:
        return f"{title}, their most since at least {reserves[0][0][:4]}"
    return f"{title}, after a high of ${peak:.1f} billion in {figures.month_label(peak_month)}"


def position_title(net: Values) -> str:
    """The latest net position against the first quarter `net` holds."""
    start_quarter, start = net[0]
    quarter, now = net[-1]
    side = (
        "liabilities exceeded its assets"
        if now < 0
        else "assets exceeded its liabilities"
    )
    title = (
        f"Peru's external {side} by {abs(now):.1f}% of GDP in "
        f"{figures.quarter_label(quarter)}"
    )
    if (now < 0) != (start < 0) or abs(now) == abs(start):
        return title
    way = "down" if abs(now) < abs(start) else "up"
    return (
        f"{title}, {way} from {abs(start):.1f}% in "
        f"{figures.quarter_label(start_quarter)}"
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
    positions = cftc_net(http, first_day)
    terms = monthly(TERMS)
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
    copper_peak = year_peak(copper)
    charts = {
        "copper": chart(
            "line",
            figures.Style(
                copper_title(copper),
                "US dollars per pound, London Metal Exchange, daily",
                BCRP,
                "$",
                2,
            ),
            {"Copper": copper},
            axis="day",
            marks=[
                {
                    "x": copper_peak[0].isoformat(),
                    "label": f"{copper_peak[0].year} peak",
                }
            ],
        ),
        "copper-positions": chart(
            "line",
            figures.Style(
                positions_title(positions),
                "Non-commercial traders' long less short COMEX copper futures, "
                "contracts, weekly",
                CFTC_SOURCE,
                "contracts",
            ),
            {"Net long contracts": positions},
            axis="day",
        ),
        "terms-of-trade": chart(
            "line",
            figures.Style(
                terms_title(terms),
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
                current_title(current),
                "Balance over the last four quarters, percent of GDP",
                BCRP,
                "%",
                1,
            ),
            {"Current account": since(current, "2012-Q1")},
            axis="quarter",
        ),
        "reserves": chart(
            "line",
            figures.Style(
                reserves_title(reserves),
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
                position_title(since(position["Net position"], "2019-Q4")),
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
    date_readme(out, max(latest_month, reserves[-1][0]))
    result: dict[str, object] = {
        "copper": changes(copper),
        "copper_peak": (copper_peak[0].isoformat(), round(copper_peak[1], 2)),
        "copper_net_long_contracts": {
            d.isoformat(): round(y) for d, y in positions[-6:]
        },
        "terms_of_trade": rounded(since(terms, f"{today.year - 1}-01")),
        "terms_of_trade_yearly": rounded(since(yearly_mean(terms), "2007")),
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
        description="Chart Peru's external accounts and the price of copper."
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
