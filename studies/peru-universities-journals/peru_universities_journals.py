"""Measure where Peru's universities publish: the SJR grade of each article's
journal in its year, the Norwegian register's levels, who cites the articles
and the world's most cited 10%.

`fetch_journals.py` fetches this folder's OpenAlex and SJR files. SUNEDU's
register, each university's article counts and the Leiden Ranking come from
the rankings article's folder. This script reads no network.
"""

import argparse
import csv
import json
import sys

from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import figures
import scimago


if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

OUT = Path(__file__).parent
REGISTER = OUT.parent / "peru-universities-rankings"
OPENALEX = "OpenAlex, fetched 2026-11-21 (CC0)"
SJR = f"OpenAlex, fetched 2026-12-08 (CC0); {scimago.SOURCE}"
LEIDEN = "OpenAlex, fetched 2026-11-21; CWTS Leiden Ranking Open Edition 2026"
# An article whose journal SJR does not list in the article's year, or whose
# journal has no ISSN in OpenAlex.
UNLISTED = "not in SJR"
# Full journal names overflow the legend.
JOURNALS = {
    "Ciencia Latina Revista Científica Multidisciplinar": "Ciencia Latina (Paraguay)",
    "Revista de Climatología": "Revista de Climatología (Spain)",
    "Horizontes Revista de Investigación en Ciencias de la Educación": (
        "Horizontes (Bolivia)"
    ),
}
WINDOW = "2021 to 2024"
# CONCYTEC's RENACYT rules of August 2021 score articles by SJR quartile.
TURN = "2021"
GROUPS = {
    "public": "Public",
    "private": "Private, licensed",
    "denied": "Licence denied",
}
SHOWN = 20
# This article is read outside Peru, where the register's acronyms mean
# nothing; its charts name each university as Peruvians say it.
NAMES = {
    "Científica": "Científica del Sur",
    "Continental": "Continental",
    "PUCP": "PUCP",
    "UCV": "César Vallejo",
    "ULima": "Universidad de Lima",
    "UNA Puno": "Altiplano (Puno)",
    "UNALM": "La Molina",
    "UNFV": "Federico Villarreal",
    "UNMSM": "San Marcos",
    "UNSA": "San Agustín (Arequipa)",
    "UNSM": "Nacional de San Martín",
    "UNT": "Nacional de Trujillo",
    "UPC": "UPC",
    "UPCH": "Cayetano Heredia",
    "UPN": "Privada del Norte",
    "UPeU": "Peruana Unión",
    "URP": "Ricardo Palma",
    "USIL": "San Ignacio de Loyola",
    "USMP": "San Martín de Porres",
    "UTP": "Tecnológica del Perú",
    "Wiener": "Norbert Wiener",
}
TOP = frozenset({"Q1", "Q2"})
GRADES = ("Q1 or Q2", "Q3, Q4 or no quartile", "Not in SJR")
NORWAY = frozenset({"norway-1", "norway-2"})


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def share(part: float, whole: float) -> float:
    return round(100 * part / whole, 1)


def group_of(university: Mapping[str, str]) -> str:
    return "denied" if university["licence"] == "denied" else university["management"]


def descending(values: Mapping[str, float]) -> dict[str, float]:
    return dict(sorted(values.items(), key=lambda kv: -kv[1]))


class Register:
    """SUNEDU's register and each university's 2021 to 2024 OpenAlex counts,
    from the rankings article's folder."""

    def __init__(self, folder: Path) -> None:
        self.universities = {
            u["code"]: u for u in read_csv(folder / "universities.csv")
        }
        self.output = {
            row["code"]: {k: int(v) for k, v in row.items() if k != "code" and v}
            for row in read_csv(folder / "output.csv")
        }

    def short(self, code: str) -> str:
        university = self.universities[code]
        if not university["short"]:
            message = f"{university['name']} is charted but has no short name"
            raise ValueError(message)
        return university["short"]

    def code(self, short: str) -> str:
        return next(c for c, u in self.universities.items() if u["short"] == short)


@dataclass(frozen=True)
class Article:
    year: str
    source: str
    universities: tuple[str, ...]
    sjr: str
    lists: frozenset[str]


class Grades:
    """Every article in the graded years signed by a university in the
    register, with the SJR quartile of its journal in the article's year and
    the national lists OpenAlex records for it."""

    def __init__(self, folder: Path) -> None:
        self.quartile = {
            (row["source"], row["year"]): row["quartile"]
            for row in read_csv(folder / "sjr.csv")
        }
        lists = {
            row["source"]: frozenset(row["lists"].split())
            for row in read_csv(folder / "sources.csv")
        }
        self.articles = [
            Article(
                row["year"],
                row["source"],
                tuple(row["universities"].split()),
                self.sjr(row["source"], row["year"]),
                lists.get(row["source"], frozenset()),
            )
            for row in read_csv(folder / "articles.csv")
            if row["universities"]
        ]

    def sjr(self, source: str, year: str) -> str:
        """The journal's SJR quartile in that year."""
        quartile = self.quartile.get((source, year), UNLISTED)
        return quartile.replace(scimago.NO_QUARTILE, "no quartile")

    def of(self, code: str) -> list[Article]:
        return [a for a in self.articles if code in a.universities]

    def largest(self, n: int) -> list[str]:
        """The `n` universities with most articles from the turn year on."""
        counts = Counter(
            c for a in self.articles if a.year >= TURN for c in a.universities
        )
        return [code for code, _ in counts.most_common(n)]

    def graded(self, source: str) -> bool:
        """Whether SJR lists the journal in any year or Norway grades it."""
        return any((source, y) in self.quartile for y in years(self)) or any(
            a.lists & NORWAY for a in self.articles if a.source == source
        )


def top_quartiles(articles: Sequence[Article]) -> float:
    return share(sum(a.sjr in TOP for a in articles), len(articles))


def unlisted(articles: Sequence[Article]) -> float:
    return share(sum(a.sjr == UNLISTED for a in articles), len(articles))


def grade_of(quartile: str) -> str:
    if quartile in TOP:
        return GRADES[0]
    return GRADES[2] if quartile == UNLISTED else GRADES[1]


def years(grades: Grades) -> list[str]:
    return sorted({a.year for a in grades.articles})


def grade_counts(grades: Grades) -> dict[str, dict[str, int]]:
    """Articles a year by the grade of their journal in that year."""
    counts = Counter((a.year, grade_of(a.sjr)) for a in grades.articles)
    return {g: {y: counts[y, g] for y in years(grades)} for g in GRADES}


def fixed_list(grades: Grades, base: str) -> dict[str, dict[str, float]]:
    """Each year's shares when every journal keeps its grade of `base`: the
    part of the change that comes from authors choosing other journals, not
    from SJR grading the same journals differently."""
    result: dict[str, dict[str, float]] = {"q1_q2_pct": {}, "not_in_sjr_pct": {}}
    for year in years(grades):
        held = [grades.sjr(a.source, base) for a in grades.articles if a.year == year]
        result["q1_q2_pct"][year] = share(sum(q in TOP for q in held), len(held))
        result["not_in_sjr_pct"][year] = share(
            sum(q == UNLISTED for q in held), len(held)
        )
    return result


def by_year(
    grades: Grades, measure: Callable[[Sequence[Article]], float]
) -> dict[str, float]:
    return {
        year: measure([a for a in grades.articles if a.year == year])
        for year in years(grades)
    }


def moved(register: Register, grades: Grades) -> dict[str, dict[str, dict[str, float]]]:
    """For the largest universities, the shares outside SJR and in Q1 or Q2 in
    the turn year and the last year."""
    first, last = TURN, years(grades)[-1]
    result: dict[str, dict[str, dict[str, float]]] = {}
    for code in grades.largest(SHOWN):
        mine = grades.of(code)
        result[register.short(code)] = {
            measure: {y: fn([a for a in mine if a.year == y]) for y in (first, last)}
            for measure, fn in (
                ("not_in_sjr_pct", unlisted),
                ("q1_q2_pct", top_quartiles),
            )
        }
    return result


def grade_mix(articles: Sequence[Article]) -> dict[str, object]:
    sjr = Counter(a.sjr for a in articles)
    outside = [a for a in articles if a.sjr == UNLISTED]
    ungraded = [a for a in outside if not NORWAY & a.lists]
    return {
        "articles": len(articles),
        "sjr_pct": {k: share(n, len(articles)) for k, n in sorted(sjr.items())},
        "neither_sjr_nor_norway_pct": share(len(ungraded), len(articles)),
        "not_in_sjr_in_scielo_pct": share(
            sum("scielo" in a.lists for a in outside), len(outside)
        ),
    }


def grades_summary(register: Register, grades: Grades) -> dict[str, object]:
    """The decade's grade mix, and the mix since the turn year for Peru, each
    group and the largest universities."""
    recent = [a for a in grades.articles if a.year >= TURN]

    def in_group(key: str) -> list[Article]:
        return [
            a
            for a in recent
            if any(group_of(register.universities[c]) == key for c in a.universities)
        ]

    return {
        "Peru": grade_mix(grades.articles),
        "Peru_since_turn": grade_mix(recent),
        "groups": {name: grade_mix(in_group(key)) for key, name in GROUPS.items()},
        "universities": {
            register.short(c): grade_mix([a for a in recent if c in a.universities])
            for c in grades.largest(SHOWN)
        },
        "not_in_sjr_pct_by_year": by_year(grades, unlisted),
        "q1_q2_pct_by_year": by_year(grades, top_quartiles),
        "articles_by_grade": grade_counts(grades),
        "fixed_list": {
            base: fixed_list(grades, base)
            for base in (years(grades)[0], TURN, years(grades)[-1])
        },
        "moved": moved(register, grades),
    }


def journals_chart(
    journals: Sequence[Mapping[str, str]],
    rows: Sequence[Mapping[str, str]],
    grades: Grades,
) -> dict[str, object]:
    names = {row["source"]: row["journal"] for row in journals}
    shown = dict.fromkeys(row["source"] for row in rows)
    if any(grades.graded(source) for source in shown):
        message = "the title says neither SJR nor the Norwegian register grades them"
        raise ValueError(message)
    total: Counter[str] = Counter()
    for row in rows:
        total[row["year"]] += int(row["peru"])
    before = sum(n for y, n in total.items() if y < "2020")
    peak = max(total, key=total.__getitem__)
    series = [
        {
            "label": JOURNALS.get(names[source], names[source]),
            "points": [
                {"x": row["year"], "y": int(row["peru"])}
                for row in rows
                if row["source"] == source
            ],
        }
        for source in shown
    ]
    return figures.chart(
        "line",
        figures.Style(
            f"Three journals outside SJR and the Norwegian register published "
            f"{before:,} Peruvian articles before 2020 and {total[peak]:,} in {peak}",
            f"Articles a year with a Peruvian author, in the three journals with most "
            f"of them in {WINDOW}",
            OPENALEX,
            "articles",
        ),
        figures.Axis("year"),
        series,
    )


def citing_shares(
    register: Register, rows: Sequence[Mapping[str, str]]
) -> dict[str, dict[str, object]]:
    """Per university, the share of works citing its sampled articles in core
    journals, theses and by the same university: pooled over the seeds, with
    the lowest and highest single seed."""
    by: defaultdict[str, list[Mapping[str, str]]] = defaultdict(list)
    for row in rows:
        by[row["code"]].append(row)
    result: dict[str, dict[str, object]] = {}
    for code, seeds in by.items():
        entry: dict[str, object] = {"samples": len(seeds)}
        for key in ("core", "dissertation", "same"):
            each = [share(int(s[key]), int(s["citing"])) for s in seeds]
            pooled = share(
                sum(int(s[key]) for s in seeds), sum(int(s["citing"]) for s in seeds)
            )
            entry[key] = {"pct": pooled, "low": min(each), "high": max(each)}
        result[register.short(code)] = entry
    return result


def citing_chart(shares: Mapping[str, Mapping[str, object]]) -> dict[str, object]:
    core = {name: entry["core"] for name, entry in shares.items()}
    order = sorted(core, key=lambda n: -core[n]["pct"])  # type: ignore[index]
    points = [
        {
            "x": NAMES[name],
            "y": core[name]["pct"],  # type: ignore[index]
            "low": core[name]["low"],  # type: ignore[index]
            "high": core[name]["high"],  # type: ignore[index]
        }
        for name in order
    ]
    high, low = points[0], points[-1]
    return figures.chart(
        "bars",
        figures.Style(
            f"{high['y']:.0f}% of the works citing {high['x']}'s articles are in "
            f"core journals, {low['y']:.0f}% of those citing {low['x']}'s",
            "Works citing three random samples of 100 articles each, 2021 to 2024; "
            "whiskers span the samples",
            OPENALEX,
            "%",
        ),
        figures.Axis("category"),
        [{"label": "Share of citing works", "points": points}],
    )


def top10_chart(
    register: Register, leiden: Mapping[str, Mapping[str, str]]
) -> dict[str, object]:
    output = {name: register.output[register.code(name)] for name in leiden}
    every = descending(
        {name: share(row["top10"], row["articles"]) for name, row in output.items()}
    )
    core = [
        {"x": NAMES[name], "y": float(row["pp_top10"])} for name, row in leiden.items()
    ]
    lead = next(iter(every))
    return figures.chart(
        "bars",
        figures.Style(
            f"{NAMES[lead]} has the most articles among the world's 10% most cited "
            f"on OpenAlex's count, {every[lead]}%, and {leiden[lead]['pp_top10']}% "
            "on Leiden's",
            f"{WINDOW}; OpenAlex counts every article and citing work, Leiden "
            "core articles, core citations and fractional authorship",
            LEIDEN,
            "%",
            1,
        ),
        figures.Axis("category"),
        [
            {
                "label": "OpenAlex, every article",
                "points": [{"x": NAMES[k], "y": v} for k, v in every.items()],
            }
        ],
        compare={"label": "Leiden Ranking", "points": core},
    )


def by_grade_chart(grades: Grades) -> dict[str, object]:
    counts = grade_counts(grades)
    first, last = years(grades)[0], years(grades)[-1]
    out, top = counts[GRADES[2]], counts[GRADES[0]]
    peak = max(out, key=out.__getitem__)
    if peak in (first, last):
        message = "the title says articles outside SJR peaked and then fell"
        raise ValueError(message)
    return figures.chart(
        "line",
        figures.Style(
            f"Articles in journals outside SJR peaked at {out[peak]:,} in {peak}; "
            f"those in Q1 or Q2 journals rose from {top[first]:,} in {first} to "
            f"{top[last]:,} in {last}",
            "Journal articles a year by a Peruvian university, by the SJR quartile "
            "of the journal in that year",
            SJR,
            "articles",
        ),
        figures.Axis("year"),
        [
            {"label": g, "points": [{"x": y, "y": n} for y, n in counts[g].items()]}
            for g in GRADES
        ],
    )


def moved_chart(register: Register, grades: Grades) -> dict[str, object]:
    shares = moved(register, grades)
    first, last = TURN, years(grades)[-1]
    out = {n: s["not_in_sjr_pct"] for n, s in shares.items()}
    order = sorted(out, key=lambda n: -out[n][last])
    fewer = sum(out[n][last] < out[n][first] for n in order)
    national = unlisted([a for a in grades.articles if a.year == last])
    return figures.chart(
        "bars",
        figures.Style(
            f"{fewer} of the {SHOWN} universities with most articles published a "
            f"smaller share outside SJR in {last} than in {first}",
            f"Share of each university's journal articles in journals SJR does not "
            f"list that year; the {SHOWN} with most articles, {WINDOW}",
            SJR,
            "%",
        ),
        figures.Axis("category"),
        [
            {
                "label": last,
                "points": [{"x": NAMES[n], "y": out[n][last]} for n in order],
            }
        ],
        compare={
            "label": first,
            "points": [{"x": NAMES[n], "y": out[n][first]} for n in order],
        },
        references={f"Peru, {last}": national},
    )


def held_chart(grades: Grades) -> dict[str, object]:
    """The share outside SJR under each year's own list and under the first
    and last lists held fixed: SJR's additions against authors' choices."""
    first, last = years(grades)[0], years(grades)[-1]
    lines = {
        "Each year's list": by_year(grades, unlisted),
        f"{first} list, every year": fixed_list(grades, first)["not_in_sjr_pct"],
        f"{last} list, every year": fixed_list(grades, last)["not_in_sjr_pct"],
    }
    held = lines[f"{last} list, every year"]
    peak = max(held, key=held.__getitem__)
    if peak in (first, last):
        message = "the title says the share on the held list peaked and then fell"
        raise ValueError(message)
    return figures.chart(
        "line",
        figures.Style(
            f"On SJR's {last} list, the share outside SJR rose to {held[peak]}% in "
            f"{peak} and fell to {held[last]}% in {last}",
            "Share of journal articles by a Peruvian university in journals SJR "
            "does not list",
            SJR,
            "%",
        ),
        figures.Axis("year"),
        [
            {
                "label": label,
                "points": [{"x": y, "y": v} for y, v in values.items()],
                # The last list carries the finding; the others are its backdrop.
                **({} if label.startswith(last) else {"context": True}),
            }
            for label, values in lines.items()
        ],
    )


def run(out: Path) -> dict[str, object]:
    register = Register(REGISTER)
    grades = Grades(OUT)
    journals = read_csv(OUT / "journals.csv")
    leiden = {row.pop("university"): row for row in read_csv(REGISTER / "leiden.csv")}
    citing = citing_shares(register, read_csv(OUT / "citing.csv"))
    charts = {
        "journals": journals_chart(
            journals, read_csv(OUT / "journal-years.csv"), grades
        ),
        "by-grade": by_grade_chart(grades),
        "moved": moved_chart(register, grades),
        "held": held_chart(grades),
        "top10": top10_chart(register, leiden),
        "citing": citing_chart(citing),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    result: dict[str, object] = {
        "journals": journals,
        "citing": citing,
        "leiden": {n: float(row["pp_top10"]) for n, row in leiden.items()},
        "grades": grades_summary(register, grades),
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Measure where Peru publishes.")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    run(args.out)
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
