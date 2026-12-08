"""Peru's inflation, the sol and the policy rate in 2026: BCRP's series on
Lima's consumer prices, firms' inflation expectations, the interbank exchange
rate and the reference rate, with the world oil prices behind Lima's fuel
prices.

BCRP publishes a month's consumer prices on the first day of the next month,
and the expectations survey about a month after it closes.
"""

import argparse
import itertools
import json
import sys

from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING

import bcrp
import figures
import fred
import httpx2
import replication


if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

OUT = Path(__file__).parent
BCRP = "BCRP, BCRPData"
PRICES = "BCRP, BCRPData, from INEI's Lima consumer price index"
CPI = "PN01273PM"
CORE = "PN01277PM"
FOOD = "PN09822PM"
# BCRP publishes fuels and transport fares as monthly changes only.
FUEL = "PN01309PM"
FARES = "PN01310PM"
EXPECTED = "PD12912AM"
RATE = "PD12301MD"
# BCRP's inflation target is 2% with a tolerance of one point either side.
TARGET = (1.0, 3.0)
BRENT = "DCOILBRENTEU"
# New York Harbor ultra-low-sulfur diesel, in dollars a gallon; a barrel holds
# 42 gallons.
DIESEL = "DDFUELNYH"
GALLONS = 42

type Values = list[tuple[str, float]]


def twelve_months(monthly: Sequence[tuple[str, float]]) -> Values:
    """Monthly percent changes compounded over each run of twelve months, for
    the months that close one."""
    result = []
    for i in range(11, len(monthly)):
        growth = 1.0
        for _, y in monthly[i - 11 : i + 1]:
            growth *= 1 + y / 100
        result.append((monthly[i][0], (growth - 1) * 100))
    return result


def month_end(daily: Sequence[tuple[date, float]]) -> Values:
    """The last value of each month."""
    result: dict[str, float] = {}
    for day, y in daily:
        result[day.strftime("%Y-%m")] = y
    return list(result.items())


def real_rate(rate: Values, expected: Values) -> Values:
    """The policy rate less the inflation firms expect over the next twelve
    months. A month the survey has not yet published uses the latest survey."""
    level = dict(expected)
    first, (last, latest) = expected[0][0], expected[-1]
    return [
        (x, y - level.get(x, latest))
        for x, y in rate
        if x >= first and (x in level or x > last)
    ]


def shared(series: Mapping[str, Values]) -> dict[str, Values]:
    """Each series cut to the periods every series has, since a line chart
    draws all its lines on one x."""
    common = set.intersection(*({x for x, _ in v} for v in series.values()))
    return {k: [(x, y) for x, y in v if x in common] for k, v in series.items()}


def since(values: Sequence[tuple[str, float]], first: str) -> Values:
    return [(x, y) for x, y in values if x >= first]


def points(values: Sequence[tuple[object, float]]) -> list[dict[str, object]]:
    return [{"x": str(x), "y": figures.y_value(y)} for x, y in values]


def line_chart(
    style: figures.Style,
    series: Mapping[str, Sequence[tuple[object, float]]],
    *,
    axis: str = "month",
    view: str | None = None,
    references: Mapping[str, float] | None = None,
    zones: Mapping[str, tuple[float, float]] | None = None,
) -> dict[str, object]:
    return figures.chart(
        "line",
        style,
        figures.Axis(axis),  # type: ignore[arg-type]
        [{"label": label, "points": points(v)} for label, v in series.items()],
        view=view,
        references=references,
        zones=zones,
    )


def last_change(values: Sequence[tuple[date, float]]) -> tuple[str, float, float]:
    """The day the value last changed, the value before and the value after."""
    for (_, before), (day, after) in zip(
        reversed(values[:-1]), reversed(values[1:]), strict=True
    ):
        if after != before:
            return day.isoformat(), before, after
    message = "the series never changes"
    raise ValueError(message)


def last_rise_before(values: Sequence[tuple[date, float]], day: str) -> str | None:
    """The last day before `day` on which the value rose."""
    rises = [
        now.isoformat()
        for (_, before), (now, after) in itertools.pairwise(values)
        if after > before and now.isoformat() < day
    ]
    return rises[-1] if rises else None


def most_since(values: Values) -> str | None:
    """The last period before the latest with a value at least as high."""
    y = values[-1][1]
    higher = [p for p, v in values[:-1] if v >= y]
    return higher[-1] if higher else None


def run_start(values: Values, floor: float) -> str | None:
    """The first period of the latest run above `floor`."""
    start = None
    for x, y in values:
        start = (start or x) if y > floor else None
    return start


def inflation_title(cpi: Values) -> str:
    month, value = cpi[-1]
    title = f"Lima's inflation was {value:.2f}% in {figures.month_label(month)}"
    previous = most_since(cpi)
    return (
        f"{title}, the most since {figures.month_label(previous)}"
        if previous
        else title
    )


def groups_title(groups: Mapping[str, Values]) -> str:
    month = groups["Fuels"][-1][0]
    fuels, fares = groups["Fuels"][-1][1], groups["Transport fares"][-1][1]
    return (
        f"Fuels cost {fuels:.1f}% more in {figures.month_label(month)} than a year "
        f"before, and transport fares {fares:.1f}% more"
    )


def expectations_title(expected: Values) -> str:
    month, value = expected[-1]
    start = run_start(expected, TARGET[1])
    if start and start != month:
        return (
            f"Firms have expected inflation above BCRP's 3% ceiling since "
            f"{figures.month_label(start)}"
        )
    return f"Firms expected {value:.2f}% inflation in {figures.month_label(month)}"


def rate_title(rate_daily: Sequence[tuple[date, float]]) -> str:
    changed, before, after = last_change(rate_daily)
    verb = "raised" if after > before else "cut"
    title = f"BCRP {verb} its rate to {after:.2f}% on {figures.day_label(changed)}"
    if after < before:
        return title
    previous = last_rise_before(rate_daily, changed)
    if previous is None:
        return title
    return f"{title}, its first rise since {figures.month_label(previous)}"


def sol_title(this_year: Sequence[tuple[date, float]], year: int) -> str:
    low, high = min(y for _, y in this_year), max(y for _, y in this_year)
    return f"The sol moved between {low:.3f} and {high:.3f} per dollar in {year}"


def before_year(values: Values, year: int) -> float:
    """The last value before `year` begins."""
    return [y for x, y in values if x < f"{year}-01-01"][-1]


def oil_title(oil: Mapping[str, Values], year: int) -> str:
    brent = oil["Brent crude"]
    start = before_year(brent, year)
    day, top = max(since(brent, f"{year}-01-01"), key=lambda v: v[1])
    peaked = figures.day_label(day, year=False)
    return (
        f"Brent crude peaked at ${top:.0f} a barrel on {peaked}, up from "
        f"${start:.0f} at the end of {year - 1}"
    )


def date_readme(out: Path, month: str) -> None:
    readme = out / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        stamp = date.fromisoformat(f"{month}-01")
        readme.write_text(replication.set_data_date(text, stamp), encoding="utf-8")


def rounded(values: Sequence[tuple[str, float]], n: int = 1) -> dict[str, float]:
    return {x: round(y, n) for x, y in values}


def run(
    client: bcrp.BcrpClient, http: httpx2.Client, out: Path, today: date
) -> dict[str, object]:
    def monthly(code: str) -> Values:
        return client.periods(code, "2014-1", f"{today.year}-12")

    year = today.year
    cpi = monthly(CPI)
    core = monthly(CORE)
    groups = shared(
        {
            "Food and beverages": monthly(FOOD),
            "Fuels": twelve_months(monthly(FUEL)),
            "Transport fares": twelve_months(monthly(FARES)),
            "Excluding food and energy": core,
        }
    )
    expected = monthly(EXPECTED)
    rate_daily = client.series(RATE, date(2015, 1, 1), today)
    sol_daily = client.series(bcrp.SOL, date(year - 1, 1, 1), today)
    oil_first = f"{year - 1}-01-01"
    oil = shared(
        {
            "Brent crude": fred.series(http, BRENT, oil_first),
            "New York diesel": [
                (x, y * GALLONS) for x, y in fred.series(http, DIESEL, oil_first)
            ],
        }
    )
    latest = cpi[-1][0]
    rate = [(x, y) for x, y in month_end(rate_daily) if x <= latest]
    rates = shared(
        {
            "Policy rate": rate,
            "Policy rate less expected inflation": real_rate(rate, expected),
        }
    )
    inflation = shared({"All prices": cpi, "Excluding food and energy": core})
    target = {"BCRP target range": TARGET}
    this_year = [(d, y) for d, y in sol_daily if d.year == year]
    charts = {
        "inflation": line_chart(
            figures.Style(
                inflation_title(cpi),
                "Lima's consumer prices, percent change on the same month a "
                "year before",
                PRICES,
                "%",
                1,
            ),
            {k: since(v, "2015-01") for k, v in inflation.items()},
            view="2019-12",
            zones=target,
        ),
        "price-groups": line_chart(
            figures.Style(
                groups_title(groups),
                "Lima's consumer prices by group, percent change on the same "
                "month a year before",
                PRICES,
                "%",
                1,
            ),
            {k: since(v, "2016-01") for k, v in groups.items()},
            view="2024-01",
        ),
        "expectations": line_chart(
            figures.Style(
                expectations_title(expected),
                "Inflation firms expect over the next twelve months, percent, "
                "BCRP's monthly survey",
                BCRP,
                "%",
                2,
            ),
            {"Expected inflation": since(expected, "2015-01")},
            view="2022-01",
            zones=target,
        ),
        "policy-rate": line_chart(
            figures.Style(
                rate_title(rate_daily),
                "Reference rate at the end of each month and the same rate less "
                "the inflation firms expect over the next twelve months, percent",
                BCRP,
                "%",
                2,
            ),
            {k: since(v, "2015-01") for k, v in rates.items()},
            view="2021-12",
        ),
        "sol": line_chart(
            figures.Style(
                sol_title(this_year, year),
                "Interbank exchange rate, soles per dollar, daily",
                BCRP,
                "",
                3,
            ),
            {"Soles per dollar": sol_daily},
            axis="day",
            view=f"{year}-01-01",
        ),
        "oil": line_chart(
            figures.Style(
                oil_title(oil, year),
                "Brent crude and New York Harbor diesel, US dollars a barrel, daily",
                f"{fred.SOURCE}; US Energy Information Administration",
                "$",
                2,
            ),
            oil,
            axis="day",
            view=f"{year}-01-01",
        ),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    date_readme(out, latest)
    low = min(this_year, key=lambda v: v[1])
    high = max(this_year, key=lambda v: v[1])
    changed, rate_before, rate_now = last_change(rate_daily)
    result: dict[str, object] = {
        "latest_month": latest,
        "inflation_pct": rounded(since(cpi, f"{year - 1}-12"), 2),
        "core_inflation_pct": rounded(since(core, f"{year - 1}-12"), 2),
        "inflation_peak_pct": max(cpi, key=lambda v: v[1]),
        "group_inflation_pct": {
            k: rounded(since(v, f"{year - 1}-12")) for k, v in groups.items()
        },
        "expected_inflation_pct": rounded(since(expected, f"{year - 1}-12"), 2),
        "policy_rate_pct": rate_now,
        "policy_rate_before_pct": rate_before,
        "policy_rate_changed": changed,
        "real_rate_pct": round(rate_now - expected[-1][1], 2),
        "real_rate_month_end_pct": rounded(
            since(rates["Policy rate less expected inflation"], f"{year - 1}-12"), 2
        ),
        "sol_latest": (sol_daily[-1][0].isoformat(), round(sol_daily[-1][1], 3)),
        "sol_low_this_year": (low[0].isoformat(), round(low[1], 3)),
        "sol_high_this_year": (high[0].isoformat(), round(high[1], 3)),
        "oil_usd_per_barrel": {
            k: {
                "end_of_last_year": round(before_year(v, year), 2),
                "peak_this_year": max(since(v, f"{year}-01-01"), key=lambda t: t[1]),
                "latest": v[-1],
            }
            for k, v in oil.items()
        },
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Chart Peru's inflation, the sol and the policy rate."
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
