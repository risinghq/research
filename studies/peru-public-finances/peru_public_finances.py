"""Peru's public finances in 2026: BCRP's series on the fiscal result, public
revenue and spending, public debt, the sovereign bonds that non-residents hold,
the EMBIG spread and the ten-year bond yield, with the IMF's debt for Peru and
four other Latin American countries. Each chart's title states what its latest
data show.

BCRP publishes the monthly fiscal result about four weeks after a month ends,
public debt about seven weeks after a quarter ends, and its annual tables
each November.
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
# The non-financial public sector's economic result over the last twelve
# months, percent of GDP over the same months.
RESULT = "PN39524FM"
# Annual, percent of GDP: current and capital revenue of the general
# government and public firms, non-financial spending, and interest.
REVENUE = "PM05769FA"
SPENDING = "PM05772FA"
INTEREST = "PM05777FA"
# Quarterly, percent of GDP: gross public debt, and debt net of the public
# sector's financial assets.
DEBT = "PN03432FQ"
NET_DEBT = "PN03481FQ"
# Quarterly, sol millions: sovereign bonds outstanding, and those held by
# non-residents.
BONDS = "PN03424FQ"
BONDS_ABROAD = "PN03426FQ"
# Daily, basis points over US Treasuries, J.P. Morgan's EMBIG Peru index.
EMBI = "PD43663XD"
# Daily, percent, the ten-year sol government bond.
YIELD = "PD31893DD"

# Decreto Legislativo 1621 of July 2024, articles 2 and 3: the deficit may not
# exceed 1.8% of GDP in 2026, and gross debt may not exceed 38% of GDP until
# it falls to 30% by 2035.
DEFICIT_CEILING_2026 = -1.8
DEBT_CEILING = 38.0

IMF = "https://www.imf.org/external/datamapper/api/v1"
IMF_SOURCE = "IMF, World Economic Outlook"
IMF_DEFICIT = "GGXCNL_NGDP"
IMF_DEBT = "GGXWDG_NGDP"
COUNTRIES = {
    "PER": "Peru",
    "CHL": "Chile",
    "MEX": "Mexico",
    "COL": "Colombia",
    "BRA": "Brazil",
}

type Values = list[tuple[str, float]]
type Daily = list[tuple[date, float]]


def ratio(part: Values, whole: Values) -> Values:
    """`part` as a percent of `whole`, for the periods both publish."""
    total = dict(whole)
    return [(x, y * 100 / total[x]) for x, y in part if total.get(x)]


def on_or_before(daily: Daily, day: date) -> tuple[date, float]:
    """The last value published on or before `day`."""
    return [v for v in daily if v[0] <= day][-1]


def moves(daily: Daily) -> dict[str, object]:
    """The latest value and its change in points since the end of last year
    and since a year before."""
    day, now = daily[-1]
    since = {
        "year_to_date": date(day.year - 1, 12, 31),
        "year": day - timedelta(days=365),
    }
    result: dict[str, object] = {"date": day.isoformat(), "value": round(now, 2)}
    for name, when in since.items():
        result[f"{name}_change"] = round(now - on_or_before(daily, when)[1], 2)
    return result


def imf(http: httpx2.Client, indicator: str, last: int) -> dict[str, Values]:
    """Each country's annual values up to `last`, in the years every country
    has: a line chart's series share one x. The IMF's later years are its
    projections."""
    response = http.get(f"{IMF}/{indicator}/{'/'.join(COUNTRIES)}")
    response.raise_for_status()
    values = response.json()["values"][indicator]
    years = set.intersection(*(set(values[code]) for code in COUNTRIES))
    return {
        name: [
            (year, float(values[code][year]))
            for year in sorted(years)
            if int(year) <= last
        ]
        for code, name in COUNTRIES.items()
    }


def scaled[X](
    values: Sequence[tuple[X, float]], factor: float
) -> list[tuple[X, float]]:
    return [(x, y * factor) for x, y in values]


def since[X](values: Sequence[tuple[X, float]], first: X) -> list[tuple[X, float]]:
    return [(x, y) for x, y in values if x >= first]  # type: ignore[operator]


def points(values: Sequence[tuple[object, float]]) -> list[dict[str, object]]:
    return [{"x": str(x), "y": figures.y_value(y)} for x, y in values]


def chart(
    kind: str,
    style: figures.Style,
    series: Mapping[str, Sequence[tuple[object, float]]],
    *,
    axis: str,
    view: str | None = None,
    references: Mapping[str, float] | None = None,
) -> dict[str, object]:
    return figures.chart(
        kind,  # type: ignore[arg-type]
        style,
        figures.Axis(axis),  # type: ignore[arg-type]
        [{"label": label, "points": points(v)} for label, v in series.items()],
        view=view,
        references=references,
    )


def date_readme(out: Path, month: str) -> None:
    readme = out / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        stamp = date.fromisoformat(f"{month}-01")
        readme.write_text(replication.set_data_date(text, stamp), encoding="utf-8")


def rounded(values: Sequence[tuple[str, float]], n: int = 1) -> dict[str, float]:
    return {x: round(y, n) for x, y in values}


def year_ends(quarterly: Values) -> Values:
    """Each year's fourth quarter, and the latest quarter."""
    return [v for v in quarterly if v[0].endswith("Q4")] + (
        [] if quarterly[-1][0].endswith("Q4") else [quarterly[-1]]
    )


def moved(now: float, before: float) -> str:
    return "rose" if now > before else "fell" if now < before else "held"


def result_title(result: Values) -> str:
    month, now = result[-1]
    if now >= 0:
        return (
            f"Peru's public sector ran a surplus of {now:.1f}% of GDP in the "
            f"twelve months to {figures.month_label(month)}"
        )
    better = [x for x, y in result[:-1] if y >= now]
    tail = f", the smallest since {figures.month_label(better[-1])}" if better else ""
    return (
        f"Peru's deficit was {-now:.1f}% of GDP in the twelve months to "
        f"{figures.month_label(month)}{tail}"
    )


def balance_title(revenue: Values, spending: Values) -> str:
    """How spending and revenue moved in the latest year both publish."""
    years = sorted(set(dict(revenue)) & set(dict(spending)))
    last, before = years[-1], years[-2]
    r, s = dict(revenue), dict(spending)
    return (
        f"Peru's public spending {moved(s[last], s[before])} to {s[last]:.1f}% "
        f"of GDP in {last}, and revenue {moved(r[last], r[before])} to "
        f"{r[last]:.1f}%"
    )


def debt_title(gross: Values) -> str:
    """The latest debt against its peak of the last five years."""
    quarter, now = gross[-1]
    peak_quarter, peak = max(gross[-20:], key=lambda v: v[1])
    if peak > now:
        return (
            f"Peru's gross public debt fell to {now:.1f}% of GDP in "
            f"{figures.quarter_label(quarter)}, from {peak:.1f}% in "
            f"{figures.quarter_label(peak_quarter)}"
        )
    return (
        f"Peru's gross public debt rose to {now:.1f}% of GDP in "
        f"{figures.quarter_label(quarter)}, its most in five years"
    )


def peers_title(gross: Mapping[str, Values]) -> str:
    year, peru = gross["Peru"][-1]
    less = [name for name, v in gross.items() if dict(v)[year] < peru]
    if not less:
        return (
            f"Peru carried the least public debt of five Latin American "
            f"countries in {year}, {peru:.1f}% of GDP"
        )
    return (
        f"Peru's public debt was {peru:.1f}% of GDP in {year}, more than "
        f"{len(less)} of four Latin American peers"
    )


def holders_title(share: Values) -> str:
    """The latest share against its low of the last four years."""
    quarter, now = share[-1]
    low_quarter, low = min(share[-16:], key=lambda v: v[1])
    tail = (
        f", up from {low:.1f}% in {figures.quarter_label(low_quarter)}"
        if low < now
        else ""
    )
    return (
        f"Non-residents held {now:.1f}% of Peru's sovereign bonds in "
        f"{figures.quarter_label(quarter)}{tail}"
    )


def spread_title(embi: Daily) -> str:
    day, now = embi[-1]
    low_day, low = min((v for v in embi if v[0].year == day.year), key=lambda v: v[1])
    if low <= min(y for _, y in embi):
        return (
            f"Peru's spread fell to {low:.0f} basis points on "
            f"{figures.day_label(low_day)}, its lowest since at least {embi[0][0].year}"
        )
    return f"Peru's spread was {now:.0f} basis points on {figures.day_label(day)}"


def yield_title(yields: Daily) -> str:
    day, now = yields[-1]
    _, start = on_or_before(yields, date(day.year - 1, 12, 31))
    return (
        f"Peru's ten-year yield {moved(now, start)} to {now:.2f}% on "
        f"{figures.day_label(day)}, from {start:.2f}% at the end of {day.year - 1}"
    )


def run(
    client: bcrp.BcrpClient, http: httpx2.Client, out: Path, today: date
) -> dict[str, object]:
    def annual(code: str) -> Values:
        return client.periods(code, "1990", str(today.year))

    def quarterly(code: str) -> Values:
        return client.periods(code, "1999-1", f"{today.year}-4")

    result = client.periods(RESULT, "2007-1", f"{today.year}-12")
    revenue = annual(REVENUE)
    spending = annual(SPENDING)
    interest = annual(INTEREST)
    debt = {"Gross debt": quarterly(DEBT), "Net debt": quarterly(NET_DEBT)}
    bonds = quarterly(BONDS)
    abroad = quarterly(BONDS_ABROAD)
    share = ratio(abroad, bonds)
    first_day = date(2016, 1, 1)
    embi = client.series(EMBI, first_day, today)
    yields = client.series(YIELD, first_day, today)
    deficit = imf(http, IMF_DEFICIT, today.year - 1)
    gross = imf(http, IMF_DEBT, today.year - 1)
    year = gross["Peru"][-1][0]
    latest = [(name, dict(v)[year]) for name, v in gross.items()]

    charts = {
        "fiscal-result": chart(
            "line",
            figures.Style(
                result_title(result),
                "Non-financial public sector, balance over the last twelve "
                "months, percent of GDP",
                BCRP,
                "%",
                1,
            ),
            {"Fiscal result": result},
            axis="month",
            view="2015-01",
            references={"2026 deficit ceiling": DEFICIT_CEILING_2026},
        ),
        "revenue-spending": chart(
            "line",
            figures.Style(
                balance_title(revenue, spending),
                "Non-financial public sector, percent of GDP, yearly",
                BCRP,
                "%",
                1,
            ),
            {"Non-financial spending": spending, "Revenue": revenue},
            axis="year",
        ),
        "public-debt": chart(
            "line",
            figures.Style(
                debt_title(debt["Gross debt"]),
                "Non-financial public sector, stock at the end of each quarter, "
                "percent of GDP",
                BCRP,
                "%",
                1,
            ),
            debt,
            axis="quarter",
            references={"Debt ceiling until 2035": DEBT_CEILING},
        ),
        "regional-debt": chart(
            "bars",
            figures.Style(
                peers_title(gross),
                f"General government gross debt, percent of GDP, {year}",
                IMF_SOURCE,
                "%",
                1,
            ),
            {"Gross debt": sorted(latest, key=lambda v: v[1])},
            axis="category",
        ),
        "bonds-non-residents": chart(
            "line",
            figures.Style(
                holders_title(share),
                "Percent of sovereign bonds outstanding at the end of each quarter",
                BCRP,
                "%",
                1,
            ),
            {"Held by non-residents": since(share, "2008-Q1")},
            axis="quarter",
        ),
        "embi": chart(
            "line",
            figures.Style(
                spread_title(embi),
                "EMBIG Peru, basis points over US Treasuries, daily",
                BCRP,
                "bp",
            ),
            {"EMBIG Peru": embi},
            axis="day",
        ),
        "bond-yield": chart(
            "line",
            figures.Style(
                yield_title(yields),
                "Sol government bond maturing in ten years, percent, daily",
                BCRP,
                "%",
                2,
            ),
            {"Ten-year yield": yields},
            axis="day",
        ),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    date_readme(out, result[-1][0])

    numbers: dict[str, object] = {
        "fiscal_result_12m_pct_gdp": rounded(since(result, f"{today.year - 1}-01")),
        "revenue_pct_gdp": rounded(since(revenue, "2017")),
        "non_financial_spending_pct_gdp": rounded(since(spending, "2017")),
        "interest_pct_gdp": rounded(since(interest, "2017")),
        "public_debt_pct_gdp": {
            k: rounded(since(year_ends(v), "2019-Q4")) for k, v in debt.items()
        },
        "non_resident_bond_share_pct": rounded(since(year_ends(share), "2019-Q4")),
        "non_resident_bonds_sol_bn": rounded(
            scaled(since(year_ends(abroad), "2019-Q4"), 0.001)
        ),
        "embi_bp": moves(embi),
        "ten_year_yield_pct": moves(yields),
        "imf_deficit_pct_gdp": {
            k: rounded(since(v, "2019")) for k, v in deficit.items()
        },
        "imf_debt_pct_gdp": {k: rounded(since(v, "2019")) for k, v in gross.items()},
    }
    text = json.dumps(numbers, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return numbers


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Chart Peru's public finances.")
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
