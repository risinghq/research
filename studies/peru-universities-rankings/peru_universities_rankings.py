"""Measure the research record of the universities in SUNEDU's register from
OpenAlex, and set the global rankings' first places in Peru beside it.

`universities.csv` is SUNEDU's register with each university's OpenAlex id.
`ranks.csv`, `leiden.csv` and `staff.csv` were read by hand from each source's
own pages. `openalex.py` fetches the OpenAlex files; this script reads no
network.

The data feed two articles: how much the universities publish, in this
folder, and where they publish, in `peru-universities-journals`. The site
reads each chart beside its article's README, so this script writes both.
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


if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

OUT = Path(__file__).parent
JOURNALS_SLUG = "peru-universities-journals"
OPENALEX = "OpenAlex, fetched 2026-11-21 (CC0)"
REGISTER = f"{OPENALEX}; SUNEDU register (ODC-BY)"
SJR = f"{OPENALEX}; SCImago Journal Rank"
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
LEIDEN = "OpenAlex, fetched 2026-11-21; CWTS Leiden Ranking Open Edition 2026"
STAFF = "OpenAlex, fetched 2026-11-21; THE World University Rankings 2027 data, with permission"
WINDOW = "2021 to 2024"
# The series start in 2015; OpenAlex is still adding 2025 articles.
FIRST = "2015"
LAST = "2024"
GROUPS = {
    "public": "Public",
    "private": "Private, licensed",
    "denied": "Licence denied",
}
FOLLOWED = ("UCV", "UNMSM", "PUCP", "UPCH", "Científica")
SHOWN = 20
# The journals article is read outside Peru, where the register's acronyms
# mean nothing; its charts name each university as Peruvians say it.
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
}
TOP = frozenset({"Q1", "Q2"})
GRADES = ("Q1 or Q2", "Q3, Q4 or no quartile", "Not in SJR")
NORWAY = frozenset({"norway-1", "norway-2"})


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def share(part: float, whole: float) -> float:
    return round(100 * part / whole, 1)


def label(university: Mapping[str, str]) -> str:
    if not university["short"]:
        message = f"{university['name']} is charted but has no short name"
        raise ValueError(message)
    return university["short"]


def bars(
    style: figures.Style, values: Mapping[str, float], series: str
) -> dict[str, object]:
    points = [{"x": name, "y": y} for name, y in values.items()]
    return figures.chart(
        "bars", style, figures.Axis("category"), [{"label": series, "points": points}]
    )


def group_of(university: Mapping[str, str]) -> str:
    return "denied" if university["licence"] == "denied" else university["management"]


def descending(values: Mapping[str, float]) -> dict[str, float]:
    return dict(sorted(values.items(), key=lambda kv: -kv[1]))


def ends(values: Mapping[str, float]) -> tuple[str, str]:
    """The names with the highest and the lowest value."""
    order = list(descending(values))
    return order[0], order[-1]


class Record:
    """The OpenAlex counts of every university with an OpenAlex record."""

    def __init__(self, folder: Path) -> None:
        self.universities = {
            u["code"]: u for u in read_csv(folder / "universities.csv")
        }
        self.output = {
            row["code"]: {k: int(v) for k, v in row.items() if k != "code" and v}
            for row in read_csv(folder / "output.csv")
        }

    def largest(self, n: int, measure: str = "articles") -> list[str]:
        return sorted(self.output, key=lambda c: -self.output[c][measure])[:n]

    def short(self, code: str) -> str:
        return label(self.universities[code])


def concentration_chart(record: Record) -> dict[str, object]:
    top = record.largest(15, "core")
    total = sum(row["core"] for row in record.output.values())
    ten = sum(record.output[c]["core"] for c in top[:10])
    return bars(
        figures.Style(
            f"Ten universities hold {share(ten, total)}% of the core-journal "
            f"articles of Peru's universities, {WINDOW}",
            f"Journal articles in core journals, {WINDOW}; the 15 universities "
            "with most",
            REGISTER,
            "",
        ),
        {record.short(c): record.output[c]["core"] for c in top},
        "Core articles",
    )


def core_share_chart(record: Record) -> dict[str, object]:
    top = record.largest(SHOWN)
    values = descending(
        {
            record.short(c): share(
                record.output[c]["core"], record.output[c]["articles"]
            )
            for c in top
        }
    )
    high, low = ends(values)
    return bars(
        figures.Style(
            f"Of the {SHOWN} universities with most articles, {high} placed "
            f"{values[high]}% in core journals and {low} {values[low]}%",
            f"Share of journal articles in core journals, {WINDOW}",
            OPENALEX,
            "%",
        ),
        values,
        "Share in core journals",
    )


def venues_shares(
    record: Record, venues: Sequence[Mapping[str, str]]
) -> dict[str, float]:
    """Each university's share of articles in its five most-used journals."""
    return descending(
        {
            record.short(row["code"]): share(
                int(row["top5"]), record.output[row["code"]]["articles"]
            )
            for row in venues
        }
    )


def per_staff(record: Record, staff: Sequence[Mapping[str, str]]) -> dict[str, float]:
    """Core articles in the window per academic staff member, with staff taken
    as THE's student count over its students per staff."""
    by_short = {
        u["short"]: code for code, u in record.universities.items() if u["short"]
    }
    return descending(
        {
            row["university"]: round(
                record.output[by_short[row["university"]]]["core"]
                / (int(row["students"]) / float(row["students_per_staff"])),
                2,
            )
            for row in staff
        }
    )


def staff_chart(values: Mapping[str, float]) -> dict[str, object]:
    high, low = ends(values)
    return bars(
        figures.Style(
            f"{high} published {values[high]:.1f} core articles per academic staff "
            f"member, {values[high] / values[low]:.0f} times {low}'s "
            f"{values[low]:.2f}",
            f"Core-journal articles {WINDOW} over staff in THE's 2027 data",
            STAFF,
            "",
            2,
        ),
        values,
        "Core articles per staff",
    )


def growth_chart(rows: Sequence[Mapping[str, str]]) -> dict[str, object]:
    core = {(row["group"], row["year"]): int(row["core"]) for row in rows}
    times = {key: core[key, LAST] / core[key, FIRST] for key in ("public", "private")}
    series = [
        {
            "label": name,
            "points": [
                {"x": row["year"], "y": int(row["core"])}
                for row in rows
                if row["group"] == key
            ],
        }
        for key, name in GROUPS.items()
    ]
    return figures.chart(
        "line",
        figures.Style(
            f"Public universities published {times['public']:.1f} times as many "
            f"core-journal articles in {LAST} as in {FIRST}, licensed private ones "
            f"{times['private']:.1f} times",
            "Core-journal articles with an author at a university of the group; "
            "2025 still filling",
            REGISTER,
            "articles",
        ),
        figures.Axis("year"),
        series,
    )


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
    record: Record, rows: Sequence[Mapping[str, str]]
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
        result[record.short(code)] = entry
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
    record: Record, leiden: Mapping[str, Mapping[str, str]]
) -> dict[str, object]:
    by_short = {
        u["short"]: code for code, u in record.universities.items() if u["short"]
    }
    every = descending(
        {
            name: share(
                record.output[by_short[name]]["top10"],
                record.output[by_short[name]]["articles"],
            )
            for name in leiden
        }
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


def followed_chart(
    record: Record, rows: Sequence[Mapping[str, str]]
) -> dict[str, object]:
    code = {record.short(c): c for c in {row["code"] for row in rows}}
    count = {(row["code"], row["year"]): int(row["articles"]) for row in rows}
    fastest = max(FOLLOWED, key=lambda n: count[code[n], LAST] / count[code[n], FIRST])
    then, now = count[code[fastest], FIRST], count[code[fastest], LAST]
    series = [
        {
            "label": name,
            "points": [
                {"x": row["year"], "y": int(row["articles"])}
                for row in rows
                if row["code"] == code[name]
            ],
        }
        for name in FOLLOWED
    ]
    return figures.chart(
        "line",
        figures.Style(
            f"{fastest} published {now:,} journal articles in {LAST}, "
            f"{now / then:.0f} times its {then:,} of {FIRST}",
            "Journal articles a year, the five universities with most; "
            "2025 still filling",
            OPENALEX,
            "articles",
        ),
        figures.Axis("year"),
        series,
    )


@dataclass(frozen=True)
class Article:
    year: str
    source: str
    universities: tuple[str, ...]
    sjr: str
    lists: frozenset[str]


class Grades:
    """Every 2021 to 2024 Peruvian article with the SJR quartile of its journal
    in the article's year and the national lists OpenAlex records for it."""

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
        ]

    def sjr(self, source: str, year: str) -> str:
        """The journal's SJR quartile in that year."""
        # SJR prints "-" for a journal it lists without a quartile.
        return self.quartile.get((source, year), UNLISTED).replace("-", "no quartile")

    def of(self, code: str) -> list[Article]:
        return [a for a in self.articles if code in a.universities]

    def largest(self, n: int) -> list[str]:
        counts = Counter(c for a in self.articles for c in a.universities)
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
    result: dict[str, dict[str, float]] = {"q1_q2_pct": {}, "in_sjr_pct": {}}
    for year in years(grades):
        held = [grades.sjr(a.source, base) for a in grades.articles if a.year == year]
        result["q1_q2_pct"][year] = share(sum(q in TOP for q in held), len(held))
        result["in_sjr_pct"][year] = share(sum(q != UNLISTED for q in held), len(held))
    return result


def moved(record: Record, grades: Grades) -> dict[str, dict[str, dict[str, float]]]:
    """For the largest universities, the first and last year's shares outside
    SJR and in Q1 or Q2."""
    first, last = years(grades)[0], years(grades)[-1]
    result: dict[str, dict[str, dict[str, float]]] = {}
    for code in grades.largest(SHOWN):
        mine = grades.of(code)
        result[record.short(code)] = {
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
    ungraded = [a for a in outside if not {"norway-1", "norway-2"} & a.lists]
    return {
        "articles": len(articles),
        "sjr_pct": {k: share(n, len(articles)) for k, n in sorted(sjr.items())},
        "neither_sjr_nor_norway_pct": share(len(ungraded), len(articles)),
        "not_in_sjr_in_scielo_pct": share(
            sum("scielo" in a.lists for a in outside), len(outside)
        ),
    }


def grades_summary(record: Record, grades: Grades) -> dict[str, object]:
    def in_group(key: str) -> list[Article]:
        return [
            a
            for a in grades.articles
            if any(group_of(record.universities[c]) == key for c in a.universities)
        ]

    return {
        "Peru": grade_mix(grades.articles),
        "groups": {name: grade_mix(in_group(key)) for key, name in GROUPS.items()},
        "universities": {
            record.short(c): grade_mix(grades.of(c)) for c in grades.largest(SHOWN)
        },
        "not_in_sjr_pct_by_year": {
            year: unlisted([a for a in grades.articles if a.year == year])
            for year in years(grades)
        },
        "q1_q2_pct_by_year": {
            year: top_quartiles([a for a in grades.articles if a.year == year])
            for year in years(grades)
        },
        "articles_by_grade": grade_counts(grades),
        "fixed_list": {
            base: fixed_list(grades, base)
            for base in (years(grades)[0], years(grades)[-1])
        },
        "moved": moved(record, grades),
    }


def by_grade_chart(grades: Grades) -> dict[str, object]:
    counts = grade_counts(grades)
    first, last = years(grades)[0], years(grades)[-1]

    def change(grade: str) -> int:
        return round(100 * (counts[grade][last] / counts[grade][first] - 1))

    top, out = change(GRADES[0]), change(GRADES[2])
    if top <= 0 or out >= 0:
        message = "the title says top journals rose and journals outside SJR fell"
        raise ValueError(message)
    return figures.chart(
        "line",
        figures.Style(
            f"From {first} to {last}, Peruvian articles in Q1 or Q2 journals rose "
            f"{top}% and those in journals outside SJR fell {-out}%",
            "Journal articles a year with a Peruvian author, by the SJR quartile of "
            "the journal in that year",
            SJR,
            "articles",
        ),
        figures.Axis("year"),
        [
            {"label": g, "points": [{"x": y, "y": n} for y, n in counts[g].items()]}
            for g in GRADES
        ],
    )


def moved_chart(record: Record, grades: Grades) -> dict[str, object]:
    shares = moved(record, grades)
    first, last = years(grades)[0], years(grades)[-1]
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


def graded_years_chart(rows: Sequence[Mapping[str, str]]) -> dict[str, object]:
    columns = {"norway_1_or_2": "Level 1 or 2", "norway_2": "Level 2"}
    year = {row["year"]: row for row in rows}
    level2 = {
        y: share(int(year[y]["norway_2"]), int(year[y]["articles"]))
        for y in (FIRST, LAST)
    }
    return figures.chart(
        "line",
        figures.Style(
            "The share of Peruvian articles in leading journals "
            f"{'fell' if level2[LAST] < level2[FIRST] else 'rose'} from "
            f"{level2[FIRST]}% in {FIRST} to {level2[LAST]}% in {LAST}",
            "Share of journal articles with a Peruvian author, by the journal's "
            "level in the Norwegian register as OpenAlex lists it today",
            f"{OPENALEX}; Norwegian Register for Scientific Journals",
            "%",
        ),
        figures.Axis("year"),
        [
            {
                "label": label,
                "points": [
                    {"x": row["year"], "y": share(int(row[key]), int(row["articles"]))}
                    for row in rows
                ],
                # Level 2 carries the finding; level 1 or 2 is its backdrop.
                **({"context": True} if key == "norway_1_or_2" else {}),
            }
            for key, label in columns.items()
        ],
    )


def leaders(ranks: Sequence[Mapping[str, str]]) -> dict[str, list[str]]:
    """Each ranking's first place in Peru; a tie lists every university."""
    result: dict[str, list[str]] = {}
    for rank in ranks:
        if rank["peru_rank"] == "1":
            result.setdefault(rank["ranking"], []).append(rank["university"])
    return result


def summary(record: Record, groups: Sequence[Mapping[str, str]]) -> dict[str, object]:
    out, unis = record.output, record.universities
    core = sorted((row["core"] for row in out.values()), reverse=True)
    total = sum(core)
    by_group: Counter[str] = Counter()
    by_lima: Counter[bool] = Counter()
    for code, row in out.items():
        u = unis[code]
        by_group[group_of(u)] += row["core"]
        by_lima[u["department"] == "Lima"] += row["core"]
    year = {(row["group"], row["year"]): row for row in groups}
    return {
        "register": len(unis),
        "with_openalex": len(out),
        "without_openalex": dict(
            Counter(u["licence"] for u in unis.values() if not u["openalex"])
        ),
        "core_summed": total,
        "top10_universities_core_pct": share(sum(core[:10]), total),
        "under_10_core": sum(1 for c in core if c < 10),
        "core_pct_by_group": {g: share(n, total) for g, n in by_group.items()},
        "lima_core_pct": share(by_lima[True], total),
        "growth_2015_2024": {
            g: {
                m: [int(year[g, "2015"][m]), int(year[g, "2024"][m])]
                for m in ("articles", "core")
            }
            for g in (*GROUPS, "Peru")
        },
    }


def run(out: Path) -> dict[str, object]:
    """Write this article's charts and numbers to `out` and the journals
    article's charts to `out`'s sibling folder of that name."""
    record = Record(OUT)
    groups = read_csv(OUT / "groups.csv")
    journals = read_csv(OUT / "journals.csv")
    leiden = {row.pop("university"): row for row in read_csv(OUT / "leiden.csv")}
    staff = per_staff(record, read_csv(OUT / "staff.csv"))
    citing = citing_shares(record, read_csv(OUT / "citing.csv"))
    grades = Grades(OUT)
    by_year = read_csv(OUT / "grades-by-year.csv")
    how_much = {
        "growth": growth_chart(groups),
        "articles": followed_chart(record, read_csv(OUT / "articles-by-year.csv")),
        "concentration": concentration_chart(record),
        "core-share": core_share_chart(record),
        "per-staff": staff_chart(staff),
    }
    where = {
        "journals": journals_chart(
            journals, read_csv(OUT / "journal-years.csv"), grades
        ),
        "by-grade": by_grade_chart(grades),
        "moved": moved_chart(record, grades),
        "graded-years": graded_years_chart(by_year),
        "top10": top10_chart(record, leiden),
        "citing": citing_chart(citing),
    }
    for name, value in how_much.items():
        figures.write(out, name, value)
    sibling = out.parent / JOURNALS_SLUG
    sibling.mkdir(exist_ok=True)
    for name, value in where.items():
        figures.write(sibling, name, value)
    result = summary(record, groups) | {
        "universities": {
            record.short(c): {
                "articles": record.output[c]["articles"],
                "core_pct": share(
                    record.output[c]["core"], record.output[c]["articles"]
                ),
            }
            for c in record.largest(SHOWN)
        },
        "venues_top5_pct": venues_shares(record, read_csv(OUT / "venues.csv")),
        "journals": journals,
        "core_per_staff": staff,
        "citing": citing,
        "leiden": {n: float(row["pp_top10"]) for n, row in leiden.items()},
        "grades": grades_summary(record, grades) | {"norway_by_year": by_year},
        "leaders": leaders(read_csv(OUT / "ranks.csv")),
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Measure Peru's university research.")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    run(args.out)
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
