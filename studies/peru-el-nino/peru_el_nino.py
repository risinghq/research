"""The 2026 coastal El Niño and Peru's economy: NOAA's sea temperatures, BCRP's
monthly GDP and prices, and SUNAT's payroll jobs by sector.

NOAA rewrites the weekly file each Monday. BCRP publishes a month's GDP about
six weeks after it ends and its CPI on the first day of the next month. SUNAT
publishes the payroll table a few months behind and revises recent months.
"""

import argparse
import json
import re
import sys

from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

import bcrp
import figures
import httpx2
import replication
import sunat


if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

OUT = Path(__file__).parent
NOAA_WEEKLY = "https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for"
NOAA = "NOAA Climate Prediction Center, weekly OISST v2.1"
BCRP = "BCRP, BCRPData"
# SUNAT's payroll rows: the whole economy, farming and fishing.
JOBS = {
    "cantidad de puestos": "Total",
    "agropecuario": "Farming",
    "pesca": "Fishing",
}
GDP = {
    "PN01728AM": "GDP",
    "PN01729AM": "Primary sectors",
    "PN01730AM": "Non-primary sectors",
}
PRIMARY = {
    "PN01713AM": "Farming",
    "PN01716AM": "Fishing",
    "PN01717AM": "Mining and hydrocarbons",
    "PN01721AM": "Processing of primary resources",
}
PRICES = {
    "PN01273PM": "All items",
    "PN09822PM": "Food and drink",
}
# The weeks around each strong warming since 1981, to find each one's peak.
# 2015-16 warmed the central Pacific, not the coast.
EPISODES = {
    "1982-83": ("1982-06-01", "1983-12-31"),
    "1997-98": ("1997-03-01", "1998-08-31"),
    "2015-16": ("2015-01-01", "2016-06-30"),
    "2017": ("2017-01-01", "2017-06-30"),
    "2023": ("2023-02-01", "2024-03-31"),
    "2026": ("2026-01-01", "2027-12-31"),
}
COASTAL = ("1982-83", "1997-98", "2017", "2023")
_WEEK = re.compile(r"^\s*(\d{2}[A-Z]{3}\d{4})")
_NUMBER = re.compile(r"-?\d+\.\d")

type Values = list[tuple[str, float]]


def parse_weekly(text: str) -> dict[str, Values]:
    """The Niño 1+2 and Niño 3.4 anomalies by week from NOAA's fixed-width
    file. Each region's columns are the temperature then its anomaly, with no
    space between them when the anomaly is negative."""
    coast: Values = []
    central: Values = []
    for line in text.splitlines():
        week = _WEEK.match(line)
        if week is None:
            continue
        day = datetime.strptime(week.group(1), "%d%b%Y").date().isoformat()
        values = [float(v) for v in _NUMBER.findall(line[week.end() :])]
        coast.append((day, values[1]))
        central.append((day, values[5]))
    return {"Niño 1+2, off Peru's coast": coast, "Niño 3.4, central Pacific": central}


def year_change(values: Sequence[tuple[str, float]]) -> Values:
    """Each month's change on the same month a year before."""
    level = dict(values)
    result = []
    for x, y in values:
        before = f"{int(x[:4]) - 1}{x[4:]}"
        if before in level:
            result.append((x, y - level[before]))
    return result


def peaks(values: Sequence[tuple[str, float]]) -> dict[str, tuple[str, float]]:
    """The week of the highest anomaly in each episode the values cover."""
    result = {}
    for name, (start, end) in EPISODES.items():
        weeks = [(x, y) for x, y in values if start <= x <= end]
        if weeks:
            result[name] = max(weeks, key=lambda t: t[1])
    return result


def points(values: Sequence[tuple[str, float]]) -> list[dict[str, object]]:
    return [{"x": x, "y": figures.y_value(y)} for x, y in values]


def since(values: Sequence[tuple[str, float]], first: str) -> Values:
    return [(x, y) for x, y in values if x >= first]


def lead(series: Mapping[str, Values], label: str) -> dict[str, Values]:
    """The series with `label` first, so the chart draws it in the subject colour."""
    return {label: series[label]} | {k: v for k, v in series.items() if k != label}


def moved(change: float, up: str = "rose", down: str = "fell", n: int = 1) -> str:
    return f"{up if change >= 0 else down} {abs(change):.{n}f}%"


def sea_title(coast: Values) -> str:
    day, value = coast[-1]
    record = max(
        ((x, y) for x, y in coast if x < day[:4]), key=lambda t: t[1], default=None
    )
    warmer = "warmer" if value >= 0 else "cooler"
    head = f"The sea off Peru is {abs(value):.1f}°C {warmer} than usual"
    if record is None:
        return head
    side = "above" if value > record[1] else "below"
    return f"{head}, {side} the peak of {record[0][:4]}"


def gdp_title(gdp: Mapping[str, Values]) -> str:
    month, primary = gdp["Primary sectors"][-1]
    rest = dict(gdp["Non-primary sectors"])[month]
    return (
        f"In the year to {figures.month_label(month)}, Peru's primary sectors "
        f"{moved(primary, 'grew', 'shrank')} and the rest of the economy "
        f"{moved(rest, 'grew', 'shrank')}"
    )


def fishing_title(fishing: Values) -> str:
    month, value = fishing[-1]
    worst_month, worst = min(since(fishing, f"{month[:4]}-01"), key=lambda t: t[1])
    if worst_month == month or worst >= 0:
        return (
            f"Fishing output {moved(value, n=0)} in the year to "
            f"{figures.month_label(month)}"
        )
    return (
        f"Fishing output in {figures.month_label(worst_month)} was "
        f"{abs(worst):.0f}% below a year before, its worst month of the year"
    )


def prices_title(prices: Mapping[str, Values]) -> str:
    food = prices["Food and drink"]
    everything = dict(prices["All items"])
    month, latest = food[-1]
    first = None
    for x, y in reversed(food):
        if x not in everything or y <= everything[x]:
            break
        first = x
    if first is None:
        return (
            f"Food prices in Lima {moved(latest)} in the year to "
            f"{figures.month_label(month)}, no faster than prices overall"
        )
    return (
        "Food prices in Lima have risen faster than prices overall since "
        f"{figures.month_label(first)}"
    )


def year_after(change: Values, peak: str) -> Values:
    """The twelve months after the month of `peak`."""
    return [(x, y) for x, y in change if x > peak[:7]][:12]


def jobs_title(change: Values, peak: str | None) -> str:
    after = year_after(change, peak) if peak else []
    if peak is None or not after:
        _, value = change[-1]
        more = "more" if value >= 0 else "fewer"
        return f"Farms declared {abs(round(value, -2)):,.0f} {more} jobs than a year before"
    falls = sum(1 for _, y in after if y < 0)
    return (
        f"Farm jobs fell in {falls} of the {len(after)} months after the "
        f"{peak[:4]} coastal El Niño peaked"
    )


def sea_chart(
    weekly: Mapping[str, Values], top: Mapping[str, tuple[str, float]], title: str
) -> dict[str, object]:
    return figures.chart(
        "line",
        figures.Style(
            title,
            "Sea surface temperature anomaly, weekly, degrees Celsius above or "
            "below the 1991-2020 mean for the week; marks at each earlier coastal "
            "El Niño's highest week",
            NOAA,
            "°C",
            1,
        ),
        figures.Axis("day"),
        [{"label": label, "points": points(v)} for label, v in weekly.items()],
        # The current episode's peak is the line's last weeks; a mark there
        # runs its label past the plot's right edge.
        marks=[
            {"x": x, "label": f"{name}, {y:+.1f}°C"}
            for name, (x, y) in top.items()
            if name in COASTAL
        ],
        references={
            "Coast's record before 2026": max(
                y for name, (_, y) in top.items() if name in COASTAL
            )
        },
    )


def growth_chart(
    title: str, subtitle: str, series: Mapping[str, Values], view: str
) -> dict[str, object]:
    return figures.chart(
        "line",
        figures.Style(title, subtitle, BCRP, "%", 1),
        figures.Axis("month"),
        [{"label": label, "points": points(v)} for label, v in series.items()],
        view=view,
    )


def jobs_chart(change: Values, peak: str | None) -> dict[str, object]:
    return figures.chart(
        "columns",
        figures.Style(
            jobs_title(change, peak),
            "Farm jobs in Peru declared by employers, change on the same month a "
            "year before, thousands",
            sunat.PAYROLL_SOURCE,
            "thousand",
            1,
        ),
        figures.Axis("month"),
        [{"label": "Farming", "points": points([(x, y / 1000) for x, y in change])}],
        marks=[{"x": peak[:7], "label": f"{peak[:4]} coastal El Niño peaks"}]
        if peak
        else [],
    )


def fishing_chart(fishing: Values) -> dict[str, object]:
    return figures.chart(
        "columns",
        figures.Style(
            fishing_title(fishing),
            "Real output of Peru's fishing sector, percent change on the same "
            "month a year before",
            BCRP,
            "%",
            1,
        ),
        figures.Axis("month"),
        [{"label": "Fishing", "points": points(since(fishing, "2025-01"))}],
        marks=[{"x": "2026-05", "label": "Anchoveta fishing halted, 12 May"}],
    )


def date_readme(out: Path, day: str) -> None:
    readme = out / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        stamp = datetime.fromisoformat(day).date()
        readme.write_text(replication.set_data_date(text, stamp), encoding="utf-8")


def rounded(values: Sequence[tuple[str, float]], n: int = 1) -> dict[str, float]:
    return {x: round(y, n) for x, y in values}


def run(client: bcrp.BcrpClient, http: httpx2.Client, out: Path) -> dict[str, object]:
    weekly_answer = http.get(NOAA_WEEKLY)
    weekly_answer.raise_for_status()
    weekly = parse_weekly(weekly_answer.text)
    jobs = sunat.payroll_jobs(sunat.fetch_payroll_jobs(http), JOBS)

    def monthly(codes: Mapping[str, str]) -> dict[str, Values]:
        return {
            label: client.periods(code, "1995-1", "2030-12")
            for code, label in codes.items()
        }

    gdp = monthly(GDP)
    primary = monthly(PRIMARY)
    prices = monthly(PRICES)
    coast = next(iter(weekly.values()))
    top = peaks(coast)
    farm = year_change(jobs["Farming"])
    charts = {
        "sea": sea_chart(weekly, top, sea_title(coast)),
        "gdp": growth_chart(
            gdp_title(gdp),
            "Peru's real GDP by kind of sector, percent change on the same month "
            "a year before",
            {k: since(v, "2015-01") for k, v in lead(gdp, "Primary sectors").items()},
            "2022-01",
        ),
        "fishing": fishing_chart(primary["Fishing"]),
        "farm-jobs": jobs_chart(farm, top["2023"][0] if "2023" in top else None),
        "prices": growth_chart(
            prices_title(prices),
            "Consumer prices in Lima, percent change on the same month a year before",
            {k: since(v, "2015-01") for k, v in lead(prices, "Food and drink").items()},
            "2025-01",
        ),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    date_readme(out, coast[-1][0])
    result: dict[str, object] = {
        "latest_week": coast[-1][0],
        "latest_anomaly_c": {k: v[-1][1] for k, v in weekly.items()},
        "record_before_2026": {
            label: max(((x, y) for x, y in v if x < "2026"), key=lambda t: t[1])
            for label, v in weekly.items()
        },
        "coast_weeks_of_2026_above_1983_peak": sum(
            1 for x, y in coast if x >= "2026" and y > top["1982-83"][1]
        ),
        "episode_peaks_c": {label: peaks(v) for label, v in weekly.items()},
        "gdp_growth_pct_2026": {
            k: rounded(since(v, "2026-01")) for k, v in gdp.items()
        },
        "primary_growth_pct_2026": {
            k: rounded(since(v, "2026-01")) for k, v in primary.items()
        },
        "prices_pct": {k: rounded(since(v, "2026-06"), 2) for k, v in prices.items()},
        "farm_jobs_latest": jobs["Farming"][-1],
        "farm_jobs_change": rounded(since(farm, "2023-01"), 0),
        "farm_jobs_change_2023_q4_mean": round(
            sum(y for x, y in farm if "2023-10" <= x <= "2023-12") / 3
        ),
        "total_jobs_latest": jobs["Total"][-1],
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Chart El Niño and Peru's economy.")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    client = bcrp.BcrpClient()
    http = httpx2.Client(
        timeout=120, follow_redirects=True, headers={"User-Agent": bcrp.USER_AGENT}
    )
    try:
        run(client, http, args.out)
    finally:
        client.close()
        http.close()
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
