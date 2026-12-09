"""How much of their investment budget Peru's municipalities spend, and how
much of it waits for December, from MEF's budget data.

`--fetch` rebuilds `local.csv` and `units.csv` from MEF's daily spending
files. It streams about 1.3 GB and takes a few minutes, so a plain run charts
the committed tables. `history.csv` holds 2012 to 2025 for all local
governments, pulled once from Consulta Amigable in a browser.
"""

import argparse
import calendar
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
SOURCE = "MEF, Datos Abiertos and Consulta Amigable"
UNIT = "million soles"
DAILY = (2025, 2026)
# The raw-line test for local governments: their level of government is the
# third column of the daily file.
PREFIX = '"M","GOBIERNOS LOCALES"'
# TIPO_ACT_PROY 2 is an investment project, 3 an activity.
PROJECT = "2"
MONEY = ("pia", "pim", "devengado")
# The daily file's name columns for a unit, read with the suffix `_NOMBRE`.
PLACE = (
    "EJECUTORA",
    "DEPARTAMENTO_EJECUTORA",
    "PROVINCIA_EJECUTORA",
    "DISTRITO_EJECUTORA",
)
MUNICIPALITY = "MUNICIPALIDAD "
# The funding rubros a municipality's projects draw on, in plain words.
RUBROS = {
    "RECURSOS ORDINARIOS": "Treasury",
    "CANON Y SOBRECANON, REGALIAS, RENTA DE ADUANAS Y PARTICIPACIONES": "Canon and royalties",
}
# Words a Spanish place name writes in lower case after its first word.
PARTICLES = {"DE", "DEL", "Y"}
HALF = 50.0
BAND = 10
SHOWN = 20
LOWEST = 15
# San Marcos in Huari, Áncash, the largest municipal investment budget after
# Lima's in 2026, and Lima Metropolitana.
NAMED = {"300163": "San Marcos (Áncash)", "301250": "Lima Metropolitana"}
MONTHS = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)

# (year, unit, rubro, month) to its PIA, PIM and devengado. MEF books the PIA
# and PIM at month 0 and spending at months 1 to 12.
Local = dict[tuple[str, str, str, int], dict[str, float]]


def keep(line: str) -> bool:
    return PREFIX in line


def rubro(row: Mapping[str, str]) -> str:
    return RUBROS.get(row["RUBRO_NOMBRE"].strip(), "Other funding")


def from_daily(rows: Iterable[dict[str, str]], local: Local) -> dict[str, list[str]]:
    """Add the project rows of a daily file to `local`; return each unit's name,
    department, province and district."""
    units: dict[str, list[str]] = {}
    for row in rows:
        if row["TIPO_ACT_PROY"] != PROJECT:
            continue
        unit = row["SEC_EJEC"]
        units[unit] = [row[f"{field}_NOMBRE"].strip() for field in PLACE]
        stages = mef.monthly(row)
        sums = local.setdefault(
            (row["ANO_EJE"], unit, rubro(row), int(row["MES_EJE"])),
            dict.fromkeys(MONEY, 0.0),
        )
        for name in MONEY:
            sums[name] += stages[name.upper()]
    return units


def fetch(client: mef.MefClient, out: Path) -> None:
    local: Local = {}
    units: dict[str, list[str]] = {}
    for year in DAILY:
        units |= from_daily(client.daily(year, keep), local)
    # The daily file holds no day, so its refresh date is the data's date.
    modified = parsedate_to_datetime(client.daily_modified(DAILY[-1]))
    source = {"daily_modified": modified.date().isoformat()}
    (out / "source.json").write_text(json.dumps(source, indent=2) + "\n")
    write_csv(
        out / "local.csv",
        ["year", "unit", "rubro", "month", *MONEY],
        [
            [y, u, r, str(m), *(f"{v[n]:.2f}" for n in MONEY)]
            for (y, u, r, m), v in sorted(local.items())
            if any(v.values())
        ],
    )
    write_csv(
        out / "units.csv",
        ["unit", "name", "department", "province", "district"],
        [[u, *n] for u, n in sorted(units.items())],
    )


def write_csv(path: Path, header: Sequence[str], rows: Iterable[Sequence[str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


class Budget:
    """One budget's PIM and its spending by month."""

    def __init__(self) -> None:
        self.pim = 0.0
        self.spent = [0.0] * 12

    def add(self, row: Mapping[str, str]) -> None:
        self.pim += float(row["pim"])
        month = int(row["month"])
        if month:
            self.spent[month - 1] += float(row["devengado"])

    def share(self, through: int) -> float:
        """Spending of January to month `through` as a share of the PIM."""
        return share(sum(self.spent[:through]), self.pim)

    def december(self) -> float:
        """December's spending as a share of the year's."""
        return share(self.spent[11], sum(self.spent))


def share(part: float, whole: float) -> float:
    return round(100 * part / whole, 1) if whole else 0.0


def totals(
    history: Iterable[Mapping[str, str]], local: Iterable[Mapping[str, str]]
) -> dict[str, Budget]:
    """All local governments' projects by year: the navigator's years before
    the daily files, then the daily files."""
    years: dict[str, Budget] = defaultdict(Budget)
    for row in history:
        if int(row["year"]) < DAILY[0]:
            years[row["year"]].add(row)
    for row in local:
        years[row["year"]].add(row)
    return dict(sorted(years.items()))


def by_unit(local: Iterable[Mapping[str, str]], year: str) -> dict[str, Budget]:
    units: dict[str, Budget] = defaultdict(Budget)
    for row in local:
        if row["year"] == year:
            units[row["unit"]].add(row)
    return dict(units)


def by_funding(local: Iterable[Mapping[str, str]], year: str) -> dict[str, Budget]:
    """The year's project money by funding rubro."""
    groups: dict[str, Budget] = defaultdict(Budget)
    for row in local:
        if row["year"] == year:
            groups[row["rubro"]].add(row)
    return dict(groups)


def municipalities(
    units: Mapping[str, Budget], names: Mapping[str, Mapping[str, str]]
) -> dict[str, Budget]:
    """The units that are municipalities and have a project budget; the rest of
    local government is the mancomunidades, groups of municipalities."""
    return {
        u: b
        for u, b in units.items()
        if names[u]["name"].startswith(MUNICIPALITY) and b.pim > 0
    }


def bands(units: Mapping[str, Budget], through: int) -> list[int]:
    """How many units spent 0 to 10% of their PIM, 10 to 20%, and so on; 100%
    and more fall in the last band."""
    counts = [0] * (100 // BAND)
    for budget in units.values():
        counts[min(int(budget.share(through) // BAND), len(counts) - 1)] += 1
    return counts


def label(names: Mapping[str, str]) -> str:
    """`MUNICIPALIDAD DISTRITAL DE SAN MARCOS` in Áncash reads `San Marcos,
    Ancash`; a provincial municipality is named for its province."""
    words = names["name"].split()
    if words[1] == "METROPOLITANA":
        return "Lima Metropolitana"
    place = " ".join(
        w.lower() if i and w in PARTICLES else w.title()
        for i, w in enumerate(words[3:])
    )
    kind = " province" if words[1] == "PROVINCIAL" else ""
    return f"{place}{kind}, {names['department'].title()}"


def through_month(day: date, year: int) -> int:
    """The last month of `year` the data holds in full on `day`."""
    return 12 if day.year > year else day.month - 1


def millions(soles: float) -> float | None:
    return figures.y_value(soles / 1e6)


def pace_title(years: Mapping[str, Budget], through: int) -> str:
    """The open year's share spent so far against the year before's."""
    open_, closed = str(DAILY[-1]), str(DAILY[-2])
    now, before = years[open_].share(through), years[closed].share(through)
    if abs(now - before) < 1:
        pace = "level with"
    else:
        pace = "ahead of" if now > before else "behind"
    return f"Local governments' {open_} spending runs {pace} {closed}'s"


def execution_title(years: Mapping[str, Budget], through: int) -> str:
    last = str(DAILY[-1])
    now = years[last].share(through)
    month = calendar.month_name[through]
    earlier = {y: b.share(through) for y, b in years.items() if y != last}
    peer = max(earlier, key=earlier.__getitem__)
    if now > earlier[peer] + 0.1:
        return (
            f"Local governments have spent more of their budget by {month} "
            f"than in any year since at least {min(years)}"
        )
    if earlier[peer] - now <= 0.1:
        return (
            f"Local governments' {month} spending matches {peer}'s, the "
            f"highest since at least {min(years)}"
        )
    beaten = [y for y, share in earlier.items() if share > now]
    return (
        f"Local governments have spent less of their budget by {month} "
        f"than in {beaten[-1]}"
    )


def december_title(closed: Mapping[str, Budget]) -> str:
    shares = {y: b.december() for y, b in closed.items()}
    return (
        f"December alone takes {shares[max(shares)]:.0f}% of local "
        "governments' yearly investment spending"
    )


def bands_title(units: Mapping[str, Mapping[str, Budget]], through: int) -> str:
    """`units` holds the municipalities of the closed year, then the open one."""
    (closed, before), (_, now) = units.items()

    def below(budgets: Mapping[str, Budget]) -> int:
        return sum(b.share(through) < HALF for b in budgets.values())

    fewer = "fewer" if below(now) < below(before) else "more"
    return (
        f"{below(now):,} municipalities have spent less than half their budget, "
        f"{fewer} than in {closed}"
    )


def largest_title(names: Mapping[str, Mapping[str, str]], shown: Sequence[str]) -> str:
    top = label(names[shown[0]])
    # "Ilabaya, Tacna, has spent", but "Lima Metropolitana has spent".
    if "," in top:
        top += ","
    return f"{top} has spent the most of the {len(shown)} largest municipal budgets"


def pace_chart(years: Mapping[str, Budget], through: int) -> dict[str, object]:
    open_year = str(DAILY[-1])
    series = []
    for year in [open_year, str(DAILY[-2]), str(DAILY[-1] - 2)]:
        months = through if year == open_year else 12
        series.append(
            {
                "label": year,
                "points": [
                    {
                        "x": MONTHS[m],
                        "y": years[year].share(m + 1) if m < months else None,
                    }
                    for m in range(12)
                ],
            }
        )
    return figures.chart(
        "line",
        figures.Style(
            pace_title(years, through),
            "Spending accrued on projects since January as a share of the "
            "year's budget after changes (PIM), all local governments",
            SOURCE,
            "%",
            1,
        ),
        figures.Axis("category"),
        series,
    )


def execution_chart(years: Mapping[str, Budget], through: int) -> dict[str, object]:
    open_year = str(DAILY[-1])
    return figures.chart(
        "columns",
        figures.Style(
            execution_title(years, through),
            f"Spending accrued on projects through {MONTHS[through - 1]} and in "
            "the whole year, as a share of the year's budget after changes (PIM)",
            SOURCE,
            "%",
            1,
        ),
        figures.Axis("year"),
        [
            {
                "label": f"Through {MONTHS[through - 1]}",
                "points": [{"x": y, "y": b.share(through)} for y, b in years.items()],
            },
            {
                "label": "Whole year",
                "points": [
                    {"x": y, "y": None if y == open_year else b.share(12)}
                    for y, b in years.items()
                ],
            },
        ],
    )


def december_chart(years: Mapping[str, Budget]) -> dict[str, object]:
    closed = {y: b for y, b in years.items() if y != str(DAILY[-1])}
    return figures.chart(
        "columns",
        figures.Style(
            december_title(closed),
            "Spending accrued on projects in December as a share of the year's, "
            "all local governments",
            SOURCE,
            "%",
            1,
        ),
        figures.Axis("year"),
        [
            {
                "label": "December",
                "points": [{"x": y, "y": b.december()} for y, b in closed.items()],
            }
        ],
        references={"An even month": 100 / 12},
    )


def bands_chart(
    units: Mapping[str, Mapping[str, Budget]], through: int
) -> dict[str, object]:
    """`units` holds the municipalities of the closed year, then the open one."""
    counts = {year: bands(budgets, through) for year, budgets in units.items()}
    return figures.chart(
        "columns",
        figures.Style(
            bands_title(units, through),
            f"Municipalities by spending accrued on projects through "
            f"{MONTHS[through - 1]} as a share of the year's budget after "
            "changes (PIM)",
            SOURCE,
            "municipalities",
        ),
        figures.Axis("category"),
        [
            {
                "label": year,
                "points": [
                    {"x": f"{i * BAND}-{(i + 1) * BAND}%", "y": n}
                    for i, n in enumerate(row)
                ],
            }
            for year, row in reversed(counts.items())
        ],
    )


def largest_chart(
    units: Mapping[str, Budget],
    names: Mapping[str, Mapping[str, str]],
    through: int,
    overall: float,
) -> dict[str, object]:
    shown = sorted(units, key=lambda u: -units[u].pim)[:SHOWN]
    shown.sort(key=lambda u: -units[u].share(through))
    return figures.chart(
        "bars",
        figures.Style(
            largest_title(names, shown),
            f"Spending accrued on projects through {MONTHS[through - 1]} as a "
            "share of the year's budget after changes (PIM)",
            SOURCE,
            "%",
            1,
        ),
        figures.Axis("category"),
        [
            {
                "label": "Share spent",
                "points": [
                    {"x": label(names[u]), "y": units[u].share(through)} for u in shown
                ],
            }
        ],
        references={"All local governments": overall},
    )


def run(tables: Path, out: Path) -> dict[str, object]:
    """Chart the tables in `tables` and write the figures to `out`."""
    history = read_csv(tables / "history.csv")
    local = read_csv(tables / "local.csv")
    names = {r["unit"]: r for r in read_csv(tables / "units.csv")}
    source = json.loads((tables / "source.json").read_text())
    day = date.fromisoformat(source["daily_modified"])
    last = str(DAILY[-1])
    closed = str(DAILY[-2])
    through = through_month(day, DAILY[-1])
    years = totals(history, local)
    now = municipalities(by_unit(local, last), names)
    before = municipalities(by_unit(local, closed), names)
    counts = {closed: bands(before, through), last: bands(now, through)}
    charts = {
        "pace": pace_chart(years, through),
        "execution": execution_chart(years, through),
        "december": december_chart(years),
        "bands": bands_chart({closed: before, last: now}, through),
        "largest": largest_chart(now, names, through, years[last].share(through)),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    date_readme(out, day)
    lowest = sorted(now, key=lambda u: (now[u].share(through), -now[u].pim))
    navigator = Budget()
    for row in history:
        if row["year"] == closed:
            navigator.add(row)
    result: dict[str, object] = {
        "data_date": day.isoformat(),
        "through_month": f"{last}-{through:02d}",
        "local_governments": {
            y: {
                "pim": round(b.pim),
                "spent_through": round(sum(b.spent[:through])),
                "share_through": b.share(through),
                "spent_year": round(sum(b.spent)),
                "share_year": b.share(12),
                "december_share": b.december(),
            }
            for y, b in years.items()
        },
        "municipalities": {
            y: {
                "count": len(u),
                "below_half": sum(b.share(through) < HALF for b in u.values()),
            }
            for y, u in ((closed, before), (last, now))
        },
        "bands": counts,
        "funding": {
            y: {
                r: {"pim": round(b.pim), "share_through": b.share(through)}
                for r, b in sorted(by_funding(local, y).items())
            }
            for y in (closed, last)
        },
        "named": {
            NAMED[u]: {
                y: {
                    "pim": round(units[u].pim),
                    "share_through": units[u].share(through),
                    "share_year": units[u].share(12),
                }
                for y, units in ((closed, before), (last, now))
                if u in units
            }
            for u in NAMED
        },
        "lowest": [
            {
                "unit": u,
                "name": label(names[u]),
                "pim": round(now[u].pim),
                "share_through": now[u].share(through),
            }
            for u in lowest[:LOWEST]
        ],
        "largest": [
            {
                "unit": u,
                "name": label(names[u]),
                "pim": round(now[u].pim),
                "share_through": now[u].share(through),
            }
            for u in sorted(now, key=lambda u: -now[u].pim)[:SHOWN]
        ],
        # Consulta Amigable and the daily file both hold the closed year; their
        # spending must agree.
        "navigator_against_daily": {
            "navigator": round(sum(navigator.spent)),
            "daily": round(sum(years[closed].spent)),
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
    parser = argparse.ArgumentParser(
        description="Chart Peru's municipal investment spending."
    )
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
