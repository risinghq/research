"""The budgets of Peru's public universities: the Treasury's 2026 cut and
where it landed, from MEF's open budget data, with San Marcos in detail.

`--fetch` rebuilds `budget.csv`, `monthly.csv` and `universities.csv` from MEF.
It streams about 5 GB of zips and takes ten minutes, so a plain run charts
the committed tables.
"""

import argparse
import csv
import json
import sys

from collections import defaultdict
from datetime import date
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import TYPE_CHECKING

import figures
import mef
import replication


if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence

OUT = Path(__file__).parent
SOURCE = "MEF, Datos Abiertos: Comparación de Presupuesto y Ejecución de Gasto"
UNIT = "million soles"
FIRST = 2012
# Years the daily file holds; the zip's 2026 columns repeat 2025.
DAILY = (2025, 2026)
UNMSM = "510"
# Pliego 540 is the Asamblea Nacional de Rectores, which SUNEDU replaced in
# 2014; every other pliego from 510 to 583 is a public university.
NOT_A_UNIVERSITY = {"540"}
# The raw-line test MEF's two files share: sector 10, then a pliego from 500.
PREFIX = '"GOBIERNO NACIONAL","10","EDUCACION","5'
KEY = ("year", "pliego", "rubro", "generica", "tipo")
# The funding a row names. The zip's FUENTE_FINANCIAMIENTO columns hold the
# rubro, the finer split (code 18, canon and royalties), while the daily file
# names the fuente (5, recursos determinados) and the rubro apart. The rubro
# is the one both carry.
SPAN_FUNDING = "FUENTE_FINANCIAMIENTO_NOMBRE"
DAILY_FUNDING = "RUBRO_NOMBRE"
MONEY = ("pia", "pim", "certificado", "devengado")
CAPITAL = "2.6"
ORDINARY = "RECURSOS ORDINARIOS"
# MEF's spending groups, the genéricas, in plain words.
GROUPS = {
    "2.1": "Pay",
    "2.2": "Pensions",
    "2.3": "Goods and services",
    "2.4": "Donations",
    "2.5": "Other spending",
    "2.6": "Investment",
}
SHOWN = 20

Budget = dict[tuple[str, ...], dict[str, float]]


def is_university(row: Mapping[str, str]) -> bool:
    code = row["PLIEGO"]
    return "510" <= code <= "599" and code not in NOT_A_UNIVERSITY


def keep(line: str) -> bool:
    return PREFIX in line


def key(year: int, row: Mapping[str, str], funding: str) -> tuple[str, ...]:
    return (
        str(year),
        row["PLIEGO"],
        row[funding].strip(),
        f"{row['TIPO_TRANSACCION']}.{row['GENERICA']}",
        row["TIPO_ACT_PROY_NOMBRE"].strip(),
    )


def add(budget: Budget, at: tuple[str, ...], stages: Mapping[str, float]) -> None:
    sums = budget.setdefault(at, dict.fromkeys(MONEY, 0.0))
    for name in MONEY:
        sums[name] += stages[name.upper()]


def from_spans(rows: Iterable[dict[str, str]], budget: Budget) -> dict[str, str]:
    """Add the zip rows' closed years to `budget`; return each pliego's name."""
    names: dict[str, str] = {}
    for row in rows:
        if not is_university(row):
            continue
        names[row["PLIEGO"]] = row["PLIEGO_NOMBRE"].strip()
        for year, stages in mef.years(row):
            if year < DAILY[-1]:
                add(budget, key(year, row, SPAN_FUNDING), stages)
    return names


def from_daily(
    rows: Iterable[dict[str, str]],
    budget: Budget,
    monthly: dict[tuple[str, str, str], float],
    *,
    annual: bool,
) -> dict[str, str]:
    """Add a daily file's months to `monthly`, and its year to `budget` when
    `annual`; return each pliego's name."""
    names: dict[str, str] = {}
    for row in rows:
        if not is_university(row):
            continue
        names[row["PLIEGO"]] = row["PLIEGO_NOMBRE"].strip()
        stages = mef.monthly(row)
        at = (row["ANO_EJE"], f"{int(row['MES_EJE']):02d}", row["PLIEGO"])
        monthly[at] = monthly.get(at, 0.0) + stages["DEVENGADO"]
        if annual:
            add(budget, key(int(row["ANO_EJE"]), row, DAILY_FUNDING), stages)
    return names


def fetch(client: mef.MefClient, out: Path) -> None:
    budget: Budget = {}
    monthly: dict[tuple[str, str, str], float] = {}
    names: dict[str, str] = {}
    for span in mef.SPANS:
        names |= from_spans(client.rows(span, keep), budget)
    for year in DAILY:
        rows = client.daily(year, keep)
        names |= from_daily(rows, budget, monthly, annual=year == DAILY[-1])
    # The daily file holds no day, so its refresh date is the data's date.
    modified = parsedate_to_datetime(client.daily_modified(DAILY[-1]))
    source = {"daily_modified": modified.date().isoformat()}
    (out / "source.json").write_text(json.dumps(source, indent=2) + "\n")
    write_csv(
        out / "budget.csv",
        [*KEY, *MONEY],
        [[*k, *(f"{v[m]:.2f}" for m in MONEY)] for k, v in sorted(budget.items())],
    )
    write_csv(
        out / "monthly.csv",
        ["year", "month", "pliego", "devengado"],
        [[*k, f"{v:.2f}"] for k, v in sorted(monthly.items())],
    )
    write_csv(
        out / "universities.csv",
        ["pliego", "mef_name"],
        sorted(names.items()),
    )


def write_csv(path: Path, header: Sequence[str], rows: Iterable[Sequence[str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


class Table:
    """budget.csv summed over whichever of its keys a question needs."""

    def __init__(self, rows: Sequence[Mapping[str, str]]) -> None:
        self.rows = [
            {**{k: r[k] for k in KEY}, **{m: float(r[m]) for m in MONEY}} for r in rows
        ]

    def total(self, money: str, **match: str) -> float:
        return sum(
            r[money]  # type: ignore[misc]
            for r in self.rows
            if all(r[k] == v for k, v in match.items())
        )

    def by(self, field: str, money: str, **match: str) -> dict[str, float]:
        sums: dict[str, float] = defaultdict(float)
        for r in self.rows:
            if all(r[k] == v for k, v in match.items()):
                sums[str(r[field])] += r[money]  # type: ignore[operator]
        return dict(sums)


def millions(soles: float) -> float | None:
    return figures.y_value(soles / 1e6)


def share(part: float, whole: float) -> float:
    return round(100 * part / whole, 1) if whole else 0.0


def years(last: int) -> list[str]:
    return [str(y) for y in range(FIRST, last + 1)]


def grew(before: float, after: float) -> str:
    ratio = after / before
    if ratio >= 2:
        return "more than doubled"
    if ratio >= 1.85:
        return "nearly doubled"
    return f"{'grown' if ratio >= 1 else 'shrunk'} {abs(ratio - 1):.0%}"


def san_marcos_chart(table: Table, last: int) -> dict[str, object]:
    now = table.total("pia", year=str(last), pliego=UNMSM)
    before = table.total("pia", year=str(last - 1), pliego=UNMSM)
    verb = "rose" if now >= before else "fell"
    return figures.chart(
        "line",
        figures.Style(
            f"San Marcos' opening budget still {verb} for {last}, to "
            f"S/ {now / 1e6:.0f} million",
            "Budget approved at the start of the year, millions of current soles",
            SOURCE,
            UNIT,
        ),
        figures.Axis("year"),
        [
            {
                "label": "Opening budget",
                "points": [
                    {
                        "x": y,
                        "y": millions(table.total("pia", year=y, pliego=UNMSM)),
                    }
                    for y in years(last)
                ],
            }
        ],
    )


def changes_title(table: Table, last: int) -> str:
    """The finding the changes chart shows: investment took the cut while pay
    grew."""
    cut = 1 - table.total("pia", year=str(last), generica=CAPITAL) / table.total(
        "pia", year=str(last - 1), generica=CAPITAL
    )
    return (
        f"Universities' {last} opening budgets cut investment {cut:.0%} "
        "while pay still grew"
    )


def changes_chart(table: Table, last: int) -> dict[str, object]:
    """The change in the opening budget from last-1 to last by spending group,
    millions of soles."""
    closed, open_ = str(last - 1), str(last)
    changes = sorted(
        (
            (
                GROUPS[g],
                table.total("pia", year=open_, generica=g)
                - table.total("pia", year=closed, generica=g),
            )
            for g in GROUPS
        ),
        key=lambda kv: kv[1],
    )
    return figures.chart(
        "bars",
        figures.Style(
            changes_title(table, last),
            f"Change in the opening budget from {closed} to {last} by spending "
            "group, all public universities, millions of current soles",
            SOURCE,
            UNIT,
        ),
        figures.Axis("category"),
        [
            {
                "label": "Change",
                "points": [
                    {"x": label, "y": millions(delta)} for label, delta in changes
                ],
            }
        ],
    )


def spent_title(table: Table, closed: int) -> str:
    unspent = 100 - share(
        table.total("devengado", year=str(closed), generica=CAPITAL),
        table.total("pim", year=str(closed), generica=CAPITAL),
    )
    return f"Universities leave {unspent:.0f}% of their investment budget unspent"


def spent_chart(table: Table, closed: int) -> dict[str, object]:
    def line(label: str, **match: str) -> dict[str, object]:
        return {
            "label": label,
            "points": [
                {
                    "x": y,
                    "y": share(
                        table.total("devengado", year=y, **match),
                        table.total("pim", year=y, **match),
                    ),
                }
                for y in years(closed)
            ],
        }

    whole = line("All spending")
    return figures.chart(
        "line",
        figures.Style(
            spent_title(table, closed),
            "Spending accrued as a share of the year's budget after changes, "
            "all public universities",
            SOURCE,
            "%",
        ),
        figures.Axis("year"),
        [
            line("Investment budget", generica=CAPITAL),
            {**whole, "context": True},
        ],
    )


def ordinary_title(table: Table, last: int) -> str:
    pia = {y: table.total("pia", year=y, rubro=ORDINARY) for y in years(last)}
    peak = max((y for y in pia if y != str(last)), key=lambda y: pia[y])
    now = pia[str(last)]
    if now >= pia[peak]:
        return f"Treasury money for public universities is the most since {FIRST}"
    cut = 1 - now / pia[peak]
    return f"Treasury money for public universities is {cut:.0%} below its {peak} peak"


def ordinary_chart(table: Table, last: int) -> dict[str, object]:
    pia = {y: table.total("pia", year=y, rubro=ORDINARY) for y in years(last)}
    return figures.chart(
        "columns",
        figures.Style(
            ordinary_title(table, last),
            "Opening budget funded by the Treasury (ordinary resources), all "
            "public universities, millions of current soles",
            SOURCE,
            UNIT,
        ),
        figures.Axis("year"),
        [
            {
                "label": "Treasury",
                "points": [{"x": y, "y": millions(pia[y])} for y in years(last)],
            }
        ],
    )


def run(tables: Path, out: Path) -> dict[str, object]:
    """Chart the tables in `tables` and write the figures to `out`."""
    table = Table(read_csv(tables / "budget.csv"))
    monthly = read_csv(tables / "monthly.csv")
    names = {
        r["pliego"]: mef.university_name(r["mef_name"])
        for r in read_csv(tables / "universities.csv")
    }
    last = DAILY[-1]
    closed = str(last - 1)
    charts = {
        "ordinary": ordinary_chart(table, last),
        "changes": changes_chart(table, last),
        "san-marcos": san_marcos_chart(table, last),
        "spent": spent_chart(table, last - 1),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    source = json.loads((tables / "source.json").read_text())
    date_readme(out, date.fromisoformat(source["daily_modified"]))
    pim = table.by("pliego", "pim", year=closed)
    spent = table.by("pliego", "devengado", year=closed)
    cap_pim = table.by("pliego", "pim", year=closed, generica=CAPITAL)
    cap_spent = table.by("pliego", "devengado", year=closed, generica=CAPITAL)
    ordinary = {
        y: round(table.total("pia", year=y, rubro=ORDINARY)) for y in years(last)
    }
    result = {
        "universities": len([c for c in pim if pim[c]]),
        "unmsm": {
            y: {m: round(table.total(m, year=y, pliego=UNMSM)) for m in MONEY}
            for y in years(last)
        },
        "ordinary_pia_all": ordinary,
        "opening_change": {
            GROUPS[g]: round(
                table.total("pia", year=str(last), generica=g)
                - table.total("pia", year=closed, generica=g)
            )
            for g in GROUPS
        },
        "pim_change": {
            "Treasury": round(
                table.total("pim", year=str(last), rubro=ORDINARY)
                - table.total("pim", year=closed, rubro=ORDINARY)
            ),
            "Investment": round(
                table.total("pim", year=str(last), generica=CAPITAL)
                - table.total("pim", year=closed, generica=CAPITAL)
            ),
            "added_in_year": round(
                table.total("pim", year=str(last)) - table.total("pia", year=str(last))
            ),
        },
        "all_execution_pct": {
            y: share(table.total("devengado", year=y), table.total("pim", year=y))
            for y in years(last - 1)
        },
        "all_capital_execution_pct": {
            y: share(
                table.total("devengado", year=y, generica=CAPITAL),
                table.total("pim", year=y, generica=CAPITAL),
            )
            for y in years(last - 1)
        },
        "execution_pct": {
            names[c]: share(spent.get(c, 0.0), pim[c])
            for c in sorted(pim, key=lambda c: -pim[c])
            if pim[c]
        },
        "capital_execution_pct": {
            names[c]: {
                "pim": round(cap_pim[c]),
                "pct": share(cap_spent.get(c, 0.0), cap_pim[c]),
            }
            for c in sorted(cap_pim, key=lambda c: -cap_pim[c])
            if cap_pim[c]
        },
        # The daily file and the zip both hold 2025; their spending must agree.
        "daily_against_zip_devengado": {
            "daily": round(
                sum(float(r["devengado"]) for r in monthly if r["year"] == closed)
            ),
            "zip": round(table.total("devengado", year=closed)),
        },
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def date_readme(out: Path, day: date) -> None:
    readme = out / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        readme.write_text(replication.set_data_date(text, day), encoding="utf-8")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Chart Peru's university budgets.")
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument(
        "--fetch", action="store_true", help="rebuild the tables from MEF"
    )
    args = parser.parse_args(argv)
    if args.fetch:
        client = mef.MefClient()
        try:
            fetch(client, OUT)
        finally:
            client.close()
    run(OUT, args.out)
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
