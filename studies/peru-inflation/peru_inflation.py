"""Peru's inflation, the sol and the policy rate in 2026: BCRP's series on
Lima's consumer prices, firms' inflation expectations, the interbank exchange
rate and the reference rate. The charts reproduce the price and monetary charts
of BBVA Research's "Situación Perú" of December 2026 from public sources;
BBVA's forecasts are not reproduced.

BCRP publishes a month's consumer prices on the first day of the next month,
and the expectations survey about a month after it closes.
"""

import argparse
import json
import sys

from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING

import bcrp
import figures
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
SOL_MONTHLY = "PN01206PM"
RATE = "PD12301MD"
# BCRP's inflation target is 2% with a tolerance of one point either side.
TARGET_TOP = 3.0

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
    """Each series cut to the months every series has, since a period chart
    draws all its lines on one x."""
    months = set.intersection(*({x for x, _ in v} for v in series.values()))
    return {k: [(x, y) for x, y in v if x in months] for k, v in series.items()}


def flat(values: Sequence[tuple[str, float]], y: float) -> Values:
    return [(x, y) for x, _ in values]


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
) -> dict[str, object]:
    return figures.chart(
        "line",
        style,
        figures.Axis(axis),  # type: ignore[arg-type]
        [{"label": label, "points": points(v)} for label, v in series.items()],
        view=view,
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


def date_readme(out: Path, month: str) -> None:
    readme = out / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        stamp = date.fromisoformat(f"{month}-01")
        readme.write_text(replication.set_data_date(text, stamp), encoding="utf-8")


def rounded(values: Sequence[tuple[str, float]], n: int = 1) -> dict[str, float]:
    return {x: round(y, n) for x, y in values}


def run(client: bcrp.BcrpClient, out: Path, today: date) -> dict[str, object]:
    def monthly(code: str) -> Values:
        return client.periods(code, "2014-1", f"{today.year}-12")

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
    sol_monthly = monthly(SOL_MONTHLY)
    rate_daily = client.series(RATE, date(2015, 1, 1), today)
    sol_daily = client.series(bcrp.SOL, date(2025, 1, 1), today)
    latest = cpi[-1][0]
    rate = [(x, y) for x, y in month_end(rate_daily) if x <= latest]
    rates = shared(
        {
            "Policy rate": rate,
            "Policy rate less expected inflation": real_rate(rate, expected),
        }
    )
    inflation = shared({"All prices": cpi, "Excluding food and energy": core})
    inflation["Top of the target range"] = flat(inflation["All prices"], TARGET_TOP)
    expectations = {
        "Expected inflation": since(expected, "2015-01"),
        "Top of the target range": flat(since(expected, "2015-01"), TARGET_TOP),
    }
    changed, rate_before, rate_now = last_change(rate_daily)
    charts = {
        "inflation": line_chart(
            figures.Style(
                "Inflation in Peru",
                "Lima's consumer prices, percent change on the same month a "
                "year before; BCRP targets 1% to 3%",
                PRICES,
                "%",
                1,
            ),
            {k: since(v, "2015-01") for k, v in inflation.items()},
            view="2019-12",
        ),
        "price-groups": line_chart(
            figures.Style(
                "Prices in Lima by group",
                "Percent change on the same month a year before",
                PRICES,
                "%",
                1,
            ),
            {k: since(v, "2016-01") for k, v in groups.items()},
            view="2024-01",
        ),
        "expectations": line_chart(
            figures.Style(
                "Inflation expected by Peru's firms",
                "Inflation firms expect over the next twelve months, percent, "
                "BCRP's monthly survey",
                BCRP,
                "%",
                2,
            ),
            expectations,
            view="2022-01",
        ),
        "policy-rate": line_chart(
            figures.Style(
                "BCRP's policy rate",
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
                "The sol against the US dollar",
                "Interbank exchange rate, soles per dollar, daily",
                BCRP,
                "",
                3,
            ),
            {"Soles per dollar": sol_daily},
            axis="day",
        ),
        "sol-monthly": line_chart(
            figures.Style(
                "The sol against the US dollar since 2015",
                "Interbank exchange rate, soles per dollar, monthly average",
                BCRP,
                "",
                3,
            ),
            {"Soles per dollar": since(sol_monthly, "2015-01")},
            view="2021-12",
        ),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    date_readme(out, latest)
    this_year = [(d, y) for d, y in sol_daily if d.year == today.year]
    low = min(this_year, key=lambda v: v[1])
    high = max(this_year, key=lambda v: v[1])
    result: dict[str, object] = {
        "latest_month": latest,
        "inflation_pct": rounded(since(cpi, "2025-12"), 2),
        "core_inflation_pct": rounded(since(core, "2025-12"), 2),
        "inflation_peak_pct": max(cpi, key=lambda v: v[1]),
        "group_inflation_pct": {
            k: rounded(since(v, "2025-12")) for k, v in groups.items()
        },
        "expected_inflation_pct": rounded(since(expected, "2025-12"), 2),
        "policy_rate_pct": rate_now,
        "policy_rate_before_pct": rate_before,
        "policy_rate_changed": changed,
        "real_rate_pct": round(rate_now - expected[-1][1], 2),
        "real_rate_month_end_pct": rounded(
            since(rates["Policy rate less expected inflation"], "2025-12"), 2
        ),
        "sol_latest": (sol_daily[-1][0].isoformat(), round(sol_daily[-1][1], 3)),
        "sol_low_this_year": (low[0].isoformat(), round(low[1], 3)),
        "sol_high_this_year": (high[0].isoformat(), round(high[1], 3)),
        "sol_monthly_average": rounded(since(sol_monthly, "2025-12"), 3),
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
    try:
        run(client, args.out, date.today())
    finally:
        client.close()
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
