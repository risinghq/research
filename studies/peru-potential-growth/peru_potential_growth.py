"""How fast Peru's economy can grow, read from seventy-five years of output.

A single year's growth mixes the economy's trend with luck: metal prices, the
weather, a rebound from a crash. The yearly pace over ten years washes out most
of that, so it is the plainest gauge of the trend. Official estimates of
potential growth come from models; they are quoted from their sources.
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
SOURCE = "BCRPData"
GDP = "PM04860AA"
POPULATION = "PM04861AA"
WINDOW = 10
ERAS = (
    (1950, 1975),
    (1975, 1992),
    (1992, 2002),
    (2002, 2013),
    (2013, 2019),
    (2019, 2025),
)
PLAN = 4.0
ESTIMATES = {
    "IMF, 2025": 2.5,
    "Fiscal Council, 2023": 2.6,
    "NowForecasting, 2026": 2.8,
}


def annual(periods: Sequence[tuple[str, float]]) -> dict[int, float]:
    return {int(name): value for name, value in periods}


def pace(levels: Mapping[int, float], start: int, end: int) -> float:
    """The yearly growth that takes the level of `start` to that of `end`, in
    percent."""
    ratio: float = (levels[end] / levels[start]) ** (1 / (end - start))
    return (ratio - 1) * 100


def per_person(
    gdp: Mapping[int, float], population: Mapping[int, float]
) -> dict[int, float]:
    return {year: gdp[year] / population[year] for year in gdp if year in population}


def decades(levels: Mapping[int, float]) -> dict[int, float]:
    """The yearly pace over the ten years ending in each year."""
    return {
        year: pace(levels, year - WINDOW, year)
        for year in sorted(levels)
        if year - WINDOW in levels
    }


def era_paces(levels: Mapping[int, float]) -> dict[str, float]:
    return {f"{start}-{end}": pace(levels, start, end) for start, end in ERAS}


def decade_chart(
    gdp: Mapping[int, float], person: Mapping[int, float]
) -> dict[str, object]:
    first, last = min(gdp), max(gdp)
    return figures.chart(
        "line",
        figures.Style(
            "Peru's growth over a decade is the slowest since the 1990s",
            f"Yearly growth over the ten years ending in each year, {first} to "
            f"{last}, percent",
            SOURCE,
            unit="%",
            decimals=1,
        ),
        figures.Axis("year"),
        [
            {
                "label": "Output",
                "points": [{"x": str(y), "y": round(v, 2)} for y, v in gdp.items()],
            },
            {
                "label": "Output per person",
                "points": [{"x": str(y), "y": round(v, 2)} for y, v in person.items()],
            },
        ],
    )


def era_chart(
    gdp: Mapping[str, float], person: Mapping[str, float]
) -> dict[str, object]:
    return figures.chart(
        "columns",
        figures.Style(
            "Since 2013 output per person has grown a fraction of its boom pace",
            "Yearly growth from the first year of each period to the last, percent",
            SOURCE,
            unit="%",
            decimals=1,
        ),
        figures.Axis("category"),
        [
            {
                "label": "Output",
                "points": [{"x": era, "y": round(v, 2)} for era, v in gdp.items()],
            },
            {
                "label": "Output per person",
                "points": [{"x": era, "y": round(v, 2)} for era, v in person.items()],
            },
        ],
    )


def estimates_chart(decade: float, last: int) -> dict[str, object]:
    bars = {f"Last ten years, to {last}": decade, **ESTIMATES}
    return figures.chart(
        "bars",
        figures.Style(
            "Every estimate of Peru's speed limit sits below the government's plan",
            "Estimates of potential growth, percent a year, with the yearly pace "
            "of the last decade",
            "BCRPData, IMF, Consejo Fiscal, NowForecasting and MEF",
            unit="%",
            decimals=1,
        ),
        figures.Axis("category"),
        [
            {
                "label": "Growth a year",
                "points": [{"x": name, "y": round(v, 2)} for name, v in bars.items()],
            }
        ],
        references={"Government plan for 2028 to 2031": PLAN},
    )


def date_readme(out: Path, year: int) -> None:
    readme = out / "README.md"
    if readme.exists():
        day = date(year, 12, 31)
        text = readme.read_text(encoding="utf-8")
        readme.write_text(replication.set_data_date(text, day), encoding="utf-8")


def run(client: bcrp.BcrpClient, out: Path) -> dict[str, object]:
    gdp = annual(client.periods(GDP, "1950", "2100"))
    population = annual(client.periods(POPULATION, "1950", "2100"))
    person = per_person(gdp, population)
    last = max(gdp)
    gdp_decades, person_decades = decades(gdp), decades(person)
    gdp_eras, person_eras = era_paces(gdp), era_paces(person)
    peak = max(gdp_decades, key=lambda y: gdp_decades[y])
    charts = {
        "decade": decade_chart(gdp_decades, person_decades),
        "eras": era_chart(gdp_eras, person_eras),
        "estimates": estimates_chart(gdp_decades[last], last),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    date_readme(out, last)
    result = {
        "last_year": last,
        "growth_pct": {
            str(y): round(pace(gdp, y - 1, y), 2) for y in range(last - 19, last + 1)
        },
        "decade_pct": {str(y): round(v, 2) for y, v in gdp_decades.items()},
        "decade_per_person_pct": {
            str(y): round(v, 2) for y, v in person_decades.items()
        },
        "peak_decade": {"year": peak, "pct": round(gdp_decades[peak], 2)},
        "last_decade_pct": round(gdp_decades[last], 2),
        "last_slower_decade_before_peak": max(
            (y for y, v in gdp_decades.items() if y < peak and v <= gdp_decades[last]),
            default=None,
        ),
        "eras_pct": {era: round(v, 2) for era, v in gdp_eras.items()},
        "eras_per_person_pct": {era: round(v, 2) for era, v in person_eras.items()},
        "population_pct": {
            era: round(v, 2) for era, v in era_paces(population).items()
        },
        "estimates_pct": ESTIMATES,
        "plan_pct": PLAN,
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Chart Peru's trend growth.")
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
