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

from collections import Counter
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
TOP = frozenset({"Q1", "Q2"})
GRADES = ("Q1 or Q2", "Q3, Q4 or no quartile", "Not in SJR")
GRADE_LABELS = dict(zip(GRADES, ("Top half", "Bottom half", "Unranked"), strict=True))
NORWAY = frozenset({"norway-1", "norway-2"})


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def share(part: float, whole: float) -> float:
    return round(100 * part / whole, 1)


def group_of(university: Mapping[str, str]) -> str:
    return "denied" if university["licence"] == "denied" else university["management"]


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

    def display(self, short: str) -> str:
        """The name a reader outside Peru can follow, for a chart label."""
        return self.universities[self.code(short)]["display"]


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
        message = "the title says the journals are unranked"
        raise ValueError(message)
    total: Counter[str] = Counter()
    for row in rows:
        total[row["year"]] += int(row["peru"])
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
            f"Three unranked foreign journals printed {total[peak]:,} Peruvian "
            f"articles in {peak}, up from almost none",
            f"Articles a year with a Peruvian author, in the three journals with most "
            f"of them in {WINDOW}",
            OPENALEX,
            "articles",
        ),
        figures.Axis("year"),
        series,
    )


def shares_title(grades: Grades) -> str:
    """The naive share: the part of each year's articles in journals that
    year's SJR list does not rank."""
    last = years(grades)[-1]
    outside = unlisted([a for a in grades.articles if a.year == last])
    return f"The share in unranked journals fell to {outside:.0f}% in {last}"


def shares_chart(grades: Grades) -> dict[str, object]:
    counts = grade_counts(grades)
    totals = {y: sum(counts[g][y] for g in GRADES) for y in years(grades)}
    return figures.chart(
        "line",
        figures.Style(
            shares_title(grades),
            "Share of each year's journal articles by a Peruvian university, "
            "by the journal's place in its field on SCImago's ranking (SJR) "
            "that year: top half (Q1 or Q2), bottom half, or not ranked",
            SJR,
            "%",
        ),
        figures.Axis("year"),
        [
            {
                "label": GRADE_LABELS[g],
                "points": [
                    {"x": y, "y": share(counts[g][y], totals[y])} for y in years(grades)
                ],
                **({} if g == GRADES[2] else {"context": True}),
            }
            for g in [GRADES[2], GRADES[0], GRADES[1]]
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
            f"{fewer} of the {SHOWN} universities with most articles put a smaller "
            f"share in unranked journals in {last} than in {first}",
            f"Share of each university's journal articles in journals SCImago's "
            f"ranking (SJR) did not list that year; the {SHOWN} with most "
            f"articles, {WINDOW}",
            SJR,
            "%",
        ),
        figures.Axis("category"),
        [
            {
                "label": last,
                "points": [
                    {"x": register.display(n), "y": out[n][last]} for n in order
                ],
            }
        ],
        compare={
            "label": first,
            "points": [{"x": register.display(n), "y": out[n][first]} for n in order],
        },
        references={f"Peru, {last}": national},
    )


def held_title(grades: Grades) -> str:
    """On the last list held fixed, the held share fell each year after the
    turn the rules point to, and the last year's fall is the steepest."""
    ordered = years(grades)
    last = ordered[-1]
    held = fixed_list(grades, last)["not_in_sjr_pct"]
    falls = {
        y: held[ordered[i - 1]] - held[y]
        for i, y in enumerate(ordered)
        if i and y > TURN
    }
    if any(fall <= 0 for fall in falls.values()):
        message = "the title says the share fell each year after the turn"
        raise ValueError(message)
    steepest = max(falls, key=falls.__getitem__)
    if steepest != last:
        message = f"the title says {last}'s fall is the steepest; {steepest}'s is"
        raise ValueError(message)
    return (
        f"On the {last} list held fixed, the unranked share fell each year "
        f"after {TURN}, steepest in {last}"
    )


def held_chart(grades: Grades) -> dict[str, object]:
    """The share outside SJR under each year's own list and under the first
    and last lists held fixed: SJR's additions against authors' choices."""
    first, last = years(grades)[0], years(grades)[-1]
    lines = {
        f"{last} ranking held fixed": fixed_list(grades, last)["not_in_sjr_pct"],
        f"{first} ranking held fixed": fixed_list(grades, first)["not_in_sjr_pct"],
        "Each year's own ranking": by_year(grades, unlisted),
    }
    return figures.chart(
        "line",
        figures.Style(
            held_title(grades),
            "Share of journal articles by a Peruvian university in journals that "
            "SCImago's ranking (SJR) does not list, with each journal judged by "
            "one year's list in every year",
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
    charts = {
        "journals": journals_chart(
            journals, read_csv(OUT / "journal-years.csv"), grades
        ),
        "shares": shares_chart(grades),
        "moved": moved_chart(register, grades),
        "held": held_chart(grades),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    result: dict[str, object] = {
        "journals": journals,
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
