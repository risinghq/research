"""Peru's external accounts in 2026: the price of copper, the export and
import price indexes behind the terms of trade, the current account, the
central bank's reserves and the country's external assets and liabilities,
from BCRP's series.

BCRP publishes the balance of payments about seven weeks after a quarter ends,
and the price indexes about six weeks after a month ends.
"""

import argparse
import calendar
import json
import sys

from datetime import date, timedelta
from pathlib import Path
from typing import TYPE_CHECKING

import bcrp
import figures
import replication


if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

OUT = Path(__file__).parent
BCRP = "BCRP, BCRPData"
# US cents per pound on the London Metal Exchange, as BCRP republishes it each
# day.
COPPER = "PD04701XD"
EXPORT_PRICES = "PN38915BM"
IMPORT_PRICES = "PN38919BM"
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
    if peak <= now:
        return f"Copper is at its highest of {day.year}"
    month = calendar.month_name[peak_day.month]
    return f"Copper has fallen {(1 - now / peak) * 100:.1f}% since its {month} peak"


def prices_title(terms: Values, exports: Values, imports: Values) -> str:
    """Which of the two price indexes drove the terms of trade after their
    latest peak."""
    peak_month, peak = max(terms, key=lambda v: v[1])
    if peak <= terms[-1][1]:
        return (
            "Peru's export prices are the highest against its import prices on record"
        )
    at_peak = dict(exports).get(peak_month)
    at_peak_m = dict(imports).get(peak_month)
    if at_peak is None or at_peak_m is None:
        return "Peru's export prices have fallen against its import prices"
    exports_change = (exports[-1][1] / at_peak - 1) * 100
    if exports_change < 0:
        return (
            f"Export prices have fallen {-exports_change:.0f}% since "
            f"{figures.month_label(peak_month)}"
        )
    imports_change = (imports[-1][1] / at_peak_m - 1) * 100
    return (
        f"Import prices have risen {imports_change:.0f}% since "
        f"{figures.month_label(peak_month)}, against {exports_change:.0f}% "
        "for export prices"
    )


def current_title(current: Values) -> str:
    """The latest four-quarter balance against the largest of the last two
    years."""
    _, now = current[-1]
    if now < 0:
        return f"Peru spends more abroad than it earns, {-now:.1f}% of GDP"
    _, peak = max(current[-8:], key=lambda v: v[1])
    verb = "has narrowed to" if peak > now else "is"
    return f"Peru's surplus with the rest of the world {verb} {now:.1f}% of GDP"


def reserves_title(reserves: Values) -> str:
    _, now = reserves[-1]
    _, peak = max(reserves, key=lambda v: v[1])
    if now >= peak * 0.98:
        return f"Peru's central bank holds a near-record ${now:.0f} billion in reserves"
    return f"Peru's central bank reserves are {(1 - now / peak) * 100:.0f}% below their high"


def position_title(net: Values) -> str:
    """The latest net position against the first quarter `net` holds."""
    _, start = net[0]
    _, now = net[-1]
    if now >= 0:
        return f"Peru owns more abroad than it owes, by {now:.0f}% of GDP"
    way = "fallen" if -now < -start else "risen"
    if start >= 0 or now == start:
        return f"Peru owes the rest of the world a net {-now:.0f}% of GDP"
    return f"Peru's net debt to the rest of the world has {way} to {-now:.0f}% of GDP"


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


def run(client: bcrp.BcrpClient, out: Path, today: date) -> dict[str, object]:
    def monthly(code: str, first: str = "2006-1") -> Values:
        return client.periods(code, first, f"{today.year}-12")

    def quarterly(code: str, first: str = "2009-1") -> Values:
        return client.periods(code, first, f"{today.year}-4")

    first_day = date(today.year - 2, 1, 1)
    copper = scaled(client.series(COPPER, first_day, today), 0.01)
    export_prices = monthly(EXPORT_PRICES)
    import_prices = monthly(IMPORT_PRICES)
    terms = monthly(TERMS)
    reserves = scaled(monthly(RESERVES, "2010-1"), 0.001)
    current = current_account(
        quarterly(CURRENT), quarterly(EXPORTS), quarterly(EXPORTS_GDP)
    )
    position = {
        "Net position": quarterly(NET_GDP),
        "Assets": quarterly(ASSETS_GDP),
        "Liabilities": quarterly(LIABILITIES_GDP),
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
        "trade-prices": chart(
            "line",
            figures.Style(
                prices_title(terms, export_prices, import_prices),
                "Indexes of the prices Peru gets for its exports and pays for "
                "its imports, 2007 = 100, monthly",
                BCRP,
                "",
                1,
            ),
            {
                "Export prices": export_prices,
                "Import prices": import_prices,
            },
            axis="month",
            view="2024-01",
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
                "Assets abroad less liabilities abroad, percent of GDP over "
                "the last four quarters, quarterly",
                BCRP,
                "%",
            ),
            {"Net position": position["Net position"]},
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
        "export_price_index": rounded(since(export_prices, f"{today.year - 1}-12")),
        "import_price_index": rounded(since(import_prices, f"{today.year - 1}-12")),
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
    try:
        run(client, args.out, date.today())
    finally:
        client.close()
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
