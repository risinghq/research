"""Peru's formal jobs and pay in 2026: BCRP's monthly series on the jobs and
pay employers declare to SUNAT, Lima's consumer prices and unemployment, and
SUNAT's payroll jobs by sector.

BCRP publishes a month's formal jobs and pay about two months after it ends.
SUNAT publishes the jobs by sector a few months behind and revises recent
months.
"""

import argparse
import io
import json
import sys

from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING

import bcrp
import figures
import httpx2
import openpyxl
import replication


if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

OUT = Path(__file__).parent
SUNAT_JOBS = (
    "https://www.sunat.gob.pe/estadisticasestudios/nota_tributaria/cdro_C7.xlsx"
)
BCRP = "BCRP, BCRPData, from SUNAT's Planilla Electrónica"
SUNAT = "SUNAT, Planilla Electrónica, cuadro C7"
JOBS = {"PN31880GM": "All formal jobs", "PN31882GM": "Private jobs"}
JOBS_LEVEL = "PN31879GM"
INCOME = "PN31884GM"
INCOME_LEVEL = "PN31883GM"
PRICES = "PN01273PM"
UNEMPLOYMENT = "PN38063GM"
# SUNAT's row labels, in the order the chart lists them. "Otros servicios"
# holds nearly every public sector job as well.
SECTORS = {
    "agropecuario": "Farming",
    "pesca": "Fishing",
    "mineria": "Mining and hydrocarbons",
    "manufactura": "Manufacturing",
    "construcci": "Construction",
    "comercio": "Trade",
    "otros servicios": "Services, public jobs included",
}
_MONTHS = {
    "ene": 1,
    "feb": 2,
    "mar": 3,
    "abr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "ago": 8,
    "set": 9,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dic": 12,
}

type Values = list[tuple[str, float]]


def parse_sectors(content: bytes) -> dict[str, Values]:
    """Payroll jobs by month for each sector of the CIIU revision 3 sheet:
    years along row 4, months along row 5, sector labels in column B."""
    sheet = openpyxl.load_workbook(io.BytesIO(content), data_only=True)["cdro_C7"]
    rows = list(sheet.iter_rows(values_only=True))
    columns: list[tuple[int, str]] = []
    year = None
    for i, (top, month) in enumerate(zip(rows[3], rows[4], strict=True)):
        if isinstance(top, int):
            year = top
        key = str(month or "").strip().rstrip(".").lower()
        if year is not None and key in _MONTHS:
            columns.append((i, f"{year}-{_MONTHS[key]:02}"))
    result: dict[str, Values] = {}
    for row in rows:
        label = str(row[1] or "").strip().lower()
        for prefix, name in SECTORS.items():
            if label.startswith(prefix) and name not in result:
                result[name] = [
                    (x, float(cell))
                    for i, x in columns
                    if isinstance(cell := row[i], int | float)
                ]
    return {name: result[name] for name in SECTORS.values() if name in result}


def year_before(month: str) -> str:
    return f"{int(month[:4]) - 1}{month[4:]}"


def real_growth(nominal: Values, prices: Values) -> Values:
    """Nominal growth on a year before, net of consumer price growth over the
    same twelve months, for the months both series cover."""
    level = dict(prices)
    return [
        (x, ((1 + y / 100) / (1 + level[x] / 100) - 1) * 100)
        for x, y in nominal
        if x in level
    ]


def shared(series: Mapping[str, Values]) -> dict[str, Values]:
    """Each series cut to the months every series has, since a period chart
    draws all its lines on one x."""
    months = set.intersection(*({x for x, _ in v} for v in series.values()))
    return {k: [(x, y) for x, y in v if x in months] for k, v in series.items()}


def since(values: Sequence[tuple[str, float]], first: str) -> Values:
    return [(x, y) for x, y in values if x >= first]


def mean(values: Sequence[tuple[str, float]], first: str, last: str) -> float:
    picked = [y for x, y in values if first <= x <= last]
    return sum(picked) / len(picked)


def quarters(values: Sequence[tuple[str, float]]) -> dict[str, float]:
    """The mean of each quarter whose three months the values all cover."""
    groups: dict[str, list[float]] = {}
    for x, y in values:
        groups.setdefault(f"{x[:4]} Q{(int(x[5:]) + 2) // 3}", []).append(y)
    return {q: round(sum(v) / 3, 1) for q, v in groups.items() if len(v) == 3}


def points(values: Sequence[tuple[str, float]]) -> list[dict[str, object]]:
    return [{"x": x, "y": figures.y_value(y)} for x, y in values]


def line_chart(
    style: figures.Style, series: Mapping[str, Values], view: str
) -> dict[str, object]:
    return figures.chart(
        "line",
        style,
        figures.Axis("month"),
        [{"label": label, "points": points(v)} for label, v in series.items()],
        view=view,
    )


def moved(change: float) -> str:
    return f"{'rose' if change >= 0 else 'fell'} {abs(change):.1f}%"


def jobs_title(growth: Values, mean_2016_2019: float) -> str:
    month, value = growth[-1]
    side = "above" if value >= mean_2016_2019 else "below"
    return (
        f"Formal jobs in Peru grew {value:.1f}% in the year to "
        f"{figures.month_label(month)}, {side} the {mean_2016_2019:.1f}% "
        "average of 2016 to 2019"
    )


def pay_title(pay: Mapping[str, Values]) -> str:
    month, nominal = pay["Average pay"][-1]
    prices = pay["Consumer prices"][-1][1]
    real = pay["Average pay after prices"][-1][1]
    return (
        f"Formal pay {moved(nominal)} in the year to "
        f"{figures.month_label(month)} and Lima's prices {moved(prices)}, so "
        f"pay after prices {moved(real)}"
    )


def sectors_title(month: str, growth: Mapping[str, float]) -> str:
    fastest = max(growth, key=lambda k: growth[k])
    return (
        f"{fastest} had {growth[fastest]:.1f}% more payroll jobs in "
        f"{figures.month_label(month)} than a year before, the fastest growth "
        "of any sector"
    )


def unemployment_title(rates: Values) -> str:
    month, value = rates[-1]
    stamp = figures.month_label(month)
    if value <= min(y for _, y in rates):
        return (
            f"Lima's unemployment rate fell to {value:.2f}% in the three months "
            f"to {stamp}, the lowest since at least {rates[0][0][:4]}"
        )
    before = dict(rates).get(year_before(month))
    tail = "" if before is None else f", against {before:.2f}% a year before"
    return f"Lima's unemployment rate was {value:.2f}% in the three months to {stamp}{tail}"


def sector_chart(
    month: str, change: Mapping[str, float], title: str
) -> dict[str, object]:
    stamp = figures.month_label(month)
    return figures.chart(
        "bars",
        figures.Style(
            title,
            f"Payroll jobs by sector, change from a year before to {stamp}, thousands",
            SUNAT,
            "thousand",
            1,
        ),
        figures.Axis("category"),
        [
            {
                "label": "Change on a year before",
                "points": [
                    {"x": k, "y": figures.y_value(v / 1000)} for k, v in change.items()
                ],
            }
        ],
    )


def date_readme(out: Path, month: str) -> None:
    readme = out / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        stamp = date.fromisoformat(f"{month}-01")
        readme.write_text(replication.set_data_date(text, stamp), encoding="utf-8")


def rounded(values: Sequence[tuple[str, float]], n: int = 1) -> dict[str, float]:
    return {x: round(y, n) for x, y in values}


def run(client: bcrp.BcrpClient, http: httpx2.Client, out: Path) -> dict[str, object]:
    answer = http.get(SUNAT_JOBS)
    answer.raise_for_status()
    sectors = parse_sectors(answer.content)

    def monthly(code: str) -> Values:
        return client.periods(code, "2015-1", "2030-12")

    jobs = {label: monthly(code) for code, label in JOBS.items()}
    jobs_level = monthly(JOBS_LEVEL)
    income = monthly(INCOME)
    income_level = monthly(INCOME_LEVEL)
    prices = monthly(PRICES)
    unemployment = monthly(UNEMPLOYMENT)
    real = real_growth(income, prices)
    pay = shared(
        {
            "Average pay": income,
            "Consumer prices": prices,
            "Average pay after prices": real,
        }
    )
    latest = jobs_level[-1][0]
    level = dict(jobs_level)
    added = [
        (x, y - level[year_before(x)])
        for x, y in since(jobs_level, "2026-01")
        if year_before(x) in level
    ]
    sector_month = min(v[-1][0] for v in sectors.values())
    sector_level = {k: dict(v) for k, v in sectors.items()}
    sector_change = {
        k: v[sector_month] - v[year_before(sector_month)]
        for k, v in sector_level.items()
    }
    sector_total = sum(v[sector_month] for v in sector_level.values())
    sector_growth = {
        k: (v[sector_month] / v[year_before(sector_month)] - 1) * 100
        for k, v in sector_level.items()
    }
    jobs_mean = {k: mean(v, "2016-01", "2019-12") for k, v in jobs.items()}
    all_jobs = "All formal jobs"
    charts = {
        "formal-jobs": line_chart(
            figures.Style(
                jobs_title(jobs[all_jobs], jobs_mean[all_jobs]),
                "Formal jobs declared by employers to SUNAT, percent change on "
                "the same month a year before",
                BCRP,
                "%",
                1,
            ),
            {k: since(v, "2016-01") for k, v in jobs.items()},
            "2022-01",
        ),
        "pay": line_chart(
            figures.Style(
                pay_title(pay),
                "Average monthly formal pay and Lima's consumer prices, percent "
                "change on the same month a year before",
                f"{BCRP}; Lima consumer prices",
                "%",
                1,
            ),
            {k: since(v, "2016-01") for k, v in pay.items()},
            "2022-01",
        ),
        "sectors": sector_chart(
            sector_month, sector_change, sectors_title(sector_month, sector_growth)
        ),
        "lima-unemployment": line_chart(
            figures.Style(
                unemployment_title(since(unemployment, "2015-01")),
                "Unemployment in Metropolitan Lima, percent of the labour force, "
                "three-month moving average",
                "BCRP, BCRPData, from INEI's Lima employment survey",
                "%",
                1,
            ),
            {"Unemployment rate": since(unemployment, "2015-01")},
            "2019-01",
        ),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    date_readme(out, latest)
    result: dict[str, object] = {
        "latest_month": latest,
        "formal_jobs_thousands": round(level[latest], 1),
        "formal_jobs_added_thousands": round(
            level[latest] - level[year_before(latest)], 1
        ),
        "formal_jobs_added_by_quarter_thousands": quarters(added),
        "jobs_growth_pct_2026": {
            k: rounded(since(v, "2026-01")) for k, v in jobs.items()
        },
        "jobs_growth_pct_mean_2016_2019": {
            k: round(v, 1) for k, v in jobs_mean.items()
        },
        "average_pay_soles": rounded(since(income_level, "2026-01"), 0),
        "pay_growth_pct_2026": {
            k: rounded(since(v, "2026-01")) for k, v in pay.items()
        },
        "pay_growth_pct_quarterly_2026": {
            k: quarters(since(v, "2026-01")) for k, v in pay.items()
        },
        "sector_month": sector_month,
        "sector_jobs_change_thousands": {
            k: round(v / 1000, 1) for k, v in sector_change.items()
        },
        "sector_jobs_change_pct": {k: round(v, 1) for k, v in sector_growth.items()},
        "sector_share_pct": {
            k: round(v[sector_month] / sector_total * 100, 1)
            for k, v in sector_level.items()
        },
        "lima_unemployment_pct": rounded(since(unemployment, "2025-01"), 2),
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Chart Peru's formal jobs and pay.")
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
