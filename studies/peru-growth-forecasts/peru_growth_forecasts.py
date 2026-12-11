"""How far BCRP's survey forecasts of Peru's growth miss, against the growth
the national accounts show now.

The survey's workbook sits behind a bot check that answers scripts with a
challenge page, so it is saved by hand from
`https://www.bcrp.gob.pe/docs/Estadisticas/Encuestas/expectativas-pbi.xlsx`
and converted with `--workbook PATH` into the committed `survey.csv`. A run
reads that table and the quarterly real GDP from BCRPData.
"""

import argparse
import csv
import json
import statistics
import sys

from pathlib import Path
from typing import TYPE_CHECKING

import bcrp
import figures
import replication


if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence

OUT = Path(__file__).parent
SURVEY = "survey.csv"
SOURCE = "BCRP, Encuesta de Expectativas Macroeconómicas and BCRPData"
# Real GDP in 2007 soles, quarterly. A year's growth is the change in the sum
# of its four quarters.
GDP = "PN02538AQ"
GROUPS = {
    "financial": "Financial system",
    "analysts": "Economic analysts",
    "firms": "Non-financial firms",
}
# Years of a shock no survey saw coming: the world financial crisis and the
# pandemic. Their misses (14 points in 2020) would swamp the averages, so the
# summaries report them with and without these years.
SHOCKS = (2009, 2020, 2021)
CASE = 2023
# The commodity boom, the slowdown after it and the years since the
# pandemic. 2004 is the first target year all three groups forecast.
ERAS = {"2004-2012": (2004, 2012), "2013-2019": (2013, 2019), "2022-2025": (2022, 2025)}
# The horizon chart runs from the first survey for a year, about 23 months
# before it ends, to December of the year itself.
LONGEST = 23
JANUARY = 11


def survey_rows(expectations: Iterable[bcrp.GrowthExpectation]) -> list[list[str]]:
    def cell(value: float | None) -> str:
        return "" if value is None else f"{value:g}"

    return [
        [e.month, str(e.target), cell(e.analysts), cell(e.financial), cell(e.firms)]
        for e in expectations
    ]


def write_survey(path: Path, expectations: Iterable[bcrp.GrowthExpectation]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["month", "target", "analysts", "financial", "firms"])
        writer.writerows(survey_rows(expectations))


def read_survey(path: Path) -> list[bcrp.GrowthExpectation]:
    def value(text: str) -> float | None:
        return float(text) if text else None

    with path.open(encoding="utf-8", newline="") as file:
        return [
            bcrp.GrowthExpectation(
                row["month"],
                int(row["target"]),
                value(row["analysts"]),
                value(row["financial"]),
                value(row["firms"]),
            )
            for row in csv.DictReader(file)
        ]


def annual_growth(quarters: Sequence[tuple[str, float]]) -> dict[int, float]:
    """Growth of each full year over the year before, in percent."""
    years: dict[int, list[float]] = {}
    for period, value in quarters:
        years.setdefault(int(period[:4]), []).append(value)
    totals = {year: sum(v) for year, v in years.items() if len(v) == 4}
    return {
        year: 100 * (total / totals[year - 1] - 1)
        for year, total in totals.items()
        if year - 1 in totals
    }


def months_left(e: bcrp.GrowthExpectation) -> int:
    """Months from the survey to December of the target year: 11 in January
    of that year, 0 in its December, 23 in January of the year before."""
    year, month = int(e.month[:4]), int(e.month[5:])
    return (e.target - year) * 12 + 12 - month


def forecasts(
    survey: Iterable[bcrp.GrowthExpectation], group: str
) -> dict[int, dict[int, float]]:
    """Each target year's forecasts by `group`, keyed by months left."""
    result: dict[int, dict[int, float]] = {}
    for e in survey:
        value: float | None = getattr(e, group)
        if value is not None and months_left(e) >= 0:
            result.setdefault(e.target, {})[months_left(e)] = value
    return result


def january(path: Mapping[int, float]) -> float | None:
    """The forecast at the start of the year: January's, or February's in the
    early years that skipped January."""
    return path.get(JANUARY, path.get(JANUARY - 1))


def misses(
    paths: Mapping[int, Mapping[int, float]], growth: Mapping[int, float]
) -> dict[int, float]:
    """The January forecast minus actual growth, by year: positive when the
    forecast was too high."""
    return {
        year: start - growth[year]
        for year, path in sorted(paths.items())
        if year in growth and (start := january(path)) is not None
    }


def mean_abs(values: Iterable[float]) -> float:
    return statistics.mean(abs(v) for v in values)


def by_horizon(
    paths: Mapping[int, Mapping[int, float]], growth: Mapping[int, float]
) -> tuple[list[int], dict[int, float]]:
    """The average miss at each number of months left, over the years that
    have a forecast at every horizon, leaving out the shocks."""
    years = [
        year
        for year, path in sorted(paths.items())
        if year in growth
        and year not in SHOCKS
        and all(k in path for k in range(LONGEST + 1))
    ]
    curve = {
        k: mean_abs(paths[year][k] - growth[year] for year in years)
        for k in range(LONGEST, -1, -1)
    }
    return years, curve


def naive(growth: Mapping[int, float], years: Iterable[int]) -> dict[str, float]:
    """The average miss of two rules a forecaster could use with no survey:
    last year's growth, and the average of the five years before."""
    years = [y for y in years if all(y - k in growth for k in range(1, 6))]
    return {
        "last_year": mean_abs(growth[y - 1] - growth[y] for y in years),
        "five_year_mean": mean_abs(
            statistics.mean(growth[y - k] for k in range(1, 6)) - growth[y]
            for y in years
        ),
    }


def case_path(survey: Iterable[bcrp.GrowthExpectation]) -> list[tuple[str, float]]:
    """The financial system's forecasts for the case year, by survey month,
    through the December of that year."""
    return [
        (e.month, e.financial)
        for e in survey
        if e.target == CASE and e.financial is not None and months_left(e) >= 0
    ]


def case_chart(path: Sequence[tuple[str, float]], actual: float) -> dict[str, object]:
    return figures.chart(
        "line",
        figures.Style(
            f"Forecasts for {CASE} fell from {path[0][1]:g}% to {path[-1][1]:g}%",
            f"Median forecast of {CASE} growth by the financial system, by survey "
            "month, percent",
            SOURCE,
            unit="%",
            decimals=1,
        ),
        figures.Axis("month"),
        [
            {
                "label": f"Forecast for {CASE}",
                "points": [{"x": month, "y": value} for month, value in path],
            }
        ],
        span={"from": f"{CASE}-01", "to": path[-1][0], "label": f"During {CASE}"},
        references={f"Actual growth in {CASE}": round(actual, 2)},
    )


def january_chart(
    paths: Mapping[int, Mapping[int, float]], growth: Mapping[int, float]
) -> dict[str, object]:
    errors = misses(paths, growth)
    return figures.chart(
        "line",
        figures.Style(
            "Forecasts ran low through the boom and high after 2013",
            "Growth of real GDP, and the financial system's median forecast for "
            "it in January of the same year, percent",
            SOURCE,
            unit="%",
            decimals=1,
        ),
        figures.Axis("year"),
        [
            {
                "label": "January forecast",
                "points": [
                    {"x": str(y), "y": round(e + growth[y], 2)}
                    for y, e in errors.items()
                ],
            },
            {
                "label": "Actual growth",
                "points": [{"x": str(y), "y": round(growth[y], 2)} for y in errors],
            },
        ],
        span={"from": "2013", "to": "2019", "label": "Slowdown"},
    )


def horizon_chart(
    curve: Mapping[int, float], years: Sequence[int]
) -> dict[str, object]:
    return figures.chart(
        "columns",
        figures.Style(
            "A forecast barely improves until the year's own data arrive",
            "Average miss of the financial system's median forecast, in "
            "percentage points, by months left until the year ends. "
            f"Target years {years[0]} to {years[-1]} without "
            f"{', '.join(map(str, SHOCKS))}.",
            SOURCE,
            unit=" points",
            decimals=1,
        ),
        figures.Axis("category"),
        [
            {
                "label": "Average miss",
                "points": [{"x": str(k), "y": round(v, 2)} for k, v in curve.items()],
            }
        ],
    )


def era_chart(
    paths_by_group: Mapping[str, Mapping[int, Mapping[int, float]]],
    growth: Mapping[int, float],
) -> dict[str, object]:
    series = []
    for group, label in GROUPS.items():
        errors = misses(paths_by_group[group], growth)
        series.append(
            {
                "label": label,
                "points": [
                    {
                        "x": era,
                        "y": round(
                            statistics.mean(
                                e for y, e in errors.items() if lo <= y <= hi
                            ),
                            2,
                        ),
                    }
                    for era, (lo, hi) in ERAS.items()
                ],
            }
        )
    return figures.chart(
        "columns",
        figures.Style(
            "Every group of forecasters erred the same way in each era",
            "Average of the January forecast minus actual growth, percentage "
            "points. Above zero, forecasts were too high.",
            SOURCE,
            unit=" points",
            decimals=1,
        ),
        figures.Axis("category"),
        series,
    )


def date_readme(out: Path, month: str) -> None:
    """Set the README's `data` line to the last day of `month`, the newest
    survey."""
    readme = out / "README.md"
    if readme.exists():
        day = replication.period_end(month)
        text = readme.read_text(encoding="utf-8")
        readme.write_text(replication.set_data_date(text, day), encoding="utf-8")


def summary(errors: Mapping[int, float]) -> dict[str, object]:
    normal = [e for y, e in errors.items() if y not in SHOCKS]
    return {
        "years": len(errors),
        "mean_abs_miss": round(mean_abs(errors.values()), 2),
        "mean_miss": round(statistics.mean(errors.values()), 2),
        "years_without_shocks": len(normal),
        "mean_abs_miss_without_shocks": round(mean_abs(normal), 2),
        "mean_miss_without_shocks": round(statistics.mean(normal), 2),
    }


def latest(survey: Sequence[bcrp.GrowthExpectation]) -> dict[str, object]:
    month = max(e.month for e in survey)
    return {
        "month": month,
        "forecasts": {
            str(e.target): {group: getattr(e, group) for group in GROUPS}
            for e in survey
            if e.month == month
        },
    }


def run(client: bcrp.BcrpClient, out: Path) -> dict[str, object]:
    survey = read_survey(out / SURVEY)
    growth = annual_growth(client.periods(GDP, "1994-1", "2030-4"))
    paths = {group: forecasts(survey, group) for group in GROUPS}
    financial = paths["financial"]
    errors = misses(financial, growth)
    years, curve = by_horizon(financial, growth)
    path = case_path(survey)
    charts = {
        "case": case_chart(path, growth[CASE]),
        "january": january_chart(financial, growth),
        "horizon": horizon_chart(curve, years),
        "eras": era_chart(paths, growth),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    date_readme(out, max(e.month for e in survey))
    normal = [y for y in errors if y not in SHOCKS]
    result = {
        "growth_pct": {str(y): round(growth[y], 2) for y in errors},
        "january_forecast_pct": {str(y): january(financial[y]) for y in errors},
        "january_miss": {str(y): round(e, 2) for y, e in errors.items()},
        "january": summary(errors),
        "by_months_left": {
            "years": years,
            "mean_abs_miss": {str(k): round(v, 2) for k, v in curve.items()},
        },
        "naive_mean_abs_miss": {
            "all_years": {k: round(v, 2) for k, v in naive(growth, errors).items()},
            "without_shocks": {
                k: round(v, 2) for k, v in naive(growth, normal).items()
            },
        },
        "eras_mean_miss": {
            group: {
                era: round(
                    statistics.mean(
                        e
                        for y, e in misses(paths[group], growth).items()
                        if lo <= y <= hi
                    ),
                    2,
                )
                for era, (lo, hi) in ERAS.items()
            }
            for group in GROUPS
        },
        "case": {
            "year": CASE,
            "first": path[0],
            "january": next(p for p in path if p[0] == f"{CASE}-01"),
            "last": path[-1],
            "actual_pct": round(growth[CASE], 2),
        },
        "latest_survey": latest(survey),
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Chart how far growth forecasts miss.")
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument(
        "--workbook",
        type=Path,
        help="a saved expectativas-pbi.xlsx to rebuild survey.csv from first",
    )
    args = parser.parse_args(argv)
    if args.workbook is not None:
        expectations = bcrp.gdp_expectations(args.workbook.read_bytes())
        write_survey(args.out / SURVEY, expectations)
    client = bcrp.BcrpClient()
    try:
        run(client, args.out)
    finally:
        client.close()
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
