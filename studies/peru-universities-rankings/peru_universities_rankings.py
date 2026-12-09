"""Measure the research record of the universities in SUNEDU's register from
OpenAlex, and set the global rankings' first places in Peru beside it.

`universities.csv` is SUNEDU's register with each university's OpenAlex id.
`ranks.csv`, `leiden.csv` and `staff.csv` were read by hand from each source's
own pages. `fetch_rankings.py` fetches the OpenAlex files; this script reads no
network. The journals article reads the register, `output.csv` and
`leiden.csv` from this folder.
"""

import argparse
import csv
import json
import sys

from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

import figures


if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

OUT = Path(__file__).parent
# The journals article's folder holds `citing.csv`.
JOURNALS = OUT.parent / "peru-universities-journals"
OPENALEX = "OpenAlex, fetched 2026-11-21 (CC0)"
LEIDEN = f"{OPENALEX}; CWTS Leiden Ranking Open Edition 2026"
REGISTER = f"{OPENALEX}; SUNEDU register (ODC-BY)"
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


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def share(part: float, whole: float) -> float:
    return round(100 * part / whole, 1)


def label(university: Mapping[str, str]) -> str:
    if not university["short"] or not university["display"]:
        message = f"{university['name']} is charted but has no short name"
        raise ValueError(message)
    return university["short"]


def bars(
    style: figures.Style,
    values: Mapping[str, float],
    series: str,
    references: Mapping[str, float] | None = None,
) -> dict[str, object]:
    points = [{"x": name, "y": y} for name, y in values.items()]
    return figures.chart(
        "bars",
        style,
        figures.Axis("category"),
        [{"label": series, "points": points}],
        references=references,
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
        """The register's acronym, the key in the data files."""
        return label(self.universities[code])

    def display(self, code: str) -> str:
        """The name a reader outside Peru can follow, for a chart label."""
        label(self.universities[code])
        return self.universities[code]["display"]

    def code(self, short: str) -> str:
        return next(c for c, u in self.universities.items() if u["short"] == short)


def citing_shares(
    record: Record, rows: Sequence[Mapping[str, str]]
) -> dict[str, dict[str, object]]:
    """Per university, the share of works citing its sampled articles in core
    journals, theses and by the same university: pooled over the seeds, with
    the lowest and highest single seed."""
    by: dict[str, list[Mapping[str, str]]] = {}
    for row in rows:
        by.setdefault(row["code"], []).append(row)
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


def citing_title(shares: Mapping[str, Mapping[str, object]]) -> str:
    core = {name: entry["core"] for name, entry in shares.items()}
    order = sorted(core, key=lambda n: -core[n]["pct"])  # type: ignore[index]
    high, low = order[0], order[-1]
    return (
        f"Works citing {high} are {figures.times(core[high]['pct'] / core[low]['pct'])} "  # type: ignore[index]
        f"as likely to be in core journals as those citing {low}"
    )


def citing_chart(
    record: Record, shares: Mapping[str, Mapping[str, object]]
) -> dict[str, object]:
    core = {name: entry["core"] for name, entry in shares.items()}
    order = sorted(core, key=lambda n: -core[n]["pct"])  # type: ignore[index]
    points = [
        {
            "x": record.display(record.code(name)),
            "y": core[name]["pct"],  # type: ignore[index]
            "low": core[name]["low"],  # type: ignore[index]
            "high": core[name]["high"],  # type: ignore[index]
        }
        for name in order
    ]
    return figures.chart(
        "bars",
        figures.Style(
            citing_title(shares),
            "Share of the works citing each university's articles that appear in "
            "core journals, the international journals that cite one another; "
            "three random samples of 100 articles each, 2021 to 2024; whiskers "
            "span the samples",
            OPENALEX,
            "%",
        ),
        figures.Axis("category"),
        [{"label": "Share of citing works", "points": points}],
    )


def top10_title(record: Record, leiden: Mapping[str, Mapping[str, str]]) -> str:
    output = {name: record.output[record.code(name)] for name in leiden}
    lead = max(output, key=lambda n: share(output[n]["top10"], output[n]["articles"]))
    core_lead = max(leiden, key=lambda n: float(leiden[n]["pp_top10"]))
    if core_lead == lead:
        message = "the title says the leader changes when only core citations count"
        raise ValueError(message)
    return (
        f"{record.display(record.code(lead))} leads Peru in highly cited "
        "articles until only citations from core journals count"
    )


def top10_chart(
    record: Record, leiden: Mapping[str, Mapping[str, str]]
) -> dict[str, object]:
    output = {name: record.output[record.code(name)] for name in leiden}
    every = descending(
        {name: share(row["top10"], row["articles"]) for name, row in output.items()}
    )
    core = [
        {"x": record.display(record.code(name)), "y": float(row["pp_top10"])}
        for name, row in leiden.items()
    ]
    return figures.chart(
        "bars",
        figures.Style(
            top10_title(record, leiden),
            f"Share of articles among the world's 10% most cited in their field, "
            f"{WINDOW}; OpenAlex counts every citing work, the Leiden Ranking only "
            "citations from core journals and fractional authorship",
            LEIDEN,
            "%",
            1,
        ),
        figures.Axis("category"),
        [
            {
                "label": "Every citation (OpenAlex)",
                "points": [
                    {"x": record.display(record.code(k)), "y": v}
                    for k, v in every.items()
                ],
            }
        ],
        compare={"label": "Core citations only (Leiden)", "points": core},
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
    return descending(
        {
            row["university"]: round(
                record.output[record.code(row["university"])]["core"]
                / (int(row["students"]) / float(row["students_per_staff"])),
                2,
            )
            for row in staff
        }
    )


def staff_chart(record: Record, values: Mapping[str, float]) -> dict[str, object]:
    names = {short: record.display(record.code(short)) for short in values}
    high, low = ends(values)
    return bars(
        figures.Style(
            f"{names[high]} published {figures.times(values[high] / values[low])} "
            f"as many core-journal articles per staff member as {names[low]}",
            f"Core-journal articles {WINDOW} per academic staff member, with "
            "staff from THE's 2027 data",
            STAFF,
            "",
            2,
        ),
        {names[short]: v for short, v in values.items()},
        "Core articles per staff",
    )


def followed_chart(
    record: Record, rows: Sequence[Mapping[str, str]]
) -> dict[str, object]:
    code = {record.short(c): c for c in {row["code"] for row in rows}}
    count = {(row["code"], row["year"]): int(row["articles"]) for row in rows}
    fastest = max(FOLLOWED, key=lambda n: count[code[n], LAST] / count[code[n], FIRST])
    growth = count[code[fastest], LAST] / count[code[fastest], FIRST]
    order = [fastest, *(n for n in FOLLOWED if n != fastest)]
    series = [
        {
            "label": record.display(code[name]),
            "points": [
                {"x": row["year"], "y": int(row["articles"])}
                for row in rows
                if row["code"] == code[name]
            ],
        }
        | ({"context": True} if name != fastest else {})
        for name in order
    ]
    return figures.chart(
        "line",
        figures.Style(
            f"{record.display(code[fastest])} published {figures.times(growth)} "
            f"as many journal articles in {LAST} as in {FIRST}",
            "Journal articles a year, the five universities with most, the "
            "others in grey; 2025 still filling",
            OPENALEX,
            "articles",
        ),
        figures.Axis("year"),
        series,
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


def run(tables: Path, out: Path) -> dict[str, object]:
    """Chart the tables in `tables` and write the figures to `out`. `tables`
    is this article's folder; the journals article's folder sits beside it."""
    record = Record(tables)
    groups = read_csv(tables / "groups.csv")
    staff = per_staff(record, read_csv(tables / "staff.csv"))
    leiden = {row.pop("university"): row for row in read_csv(tables / "leiden.csv")}
    citing = citing_shares(
        record, read_csv(tables.parent / "peru-universities-journals" / "citing.csv")
    )
    charts = {
        "articles": followed_chart(record, read_csv(tables / "articles-by-year.csv")),
        "per-staff": staff_chart(record, staff),
        "top10": top10_chart(record, leiden),
        "citing": citing_chart(record, citing),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    result = summary(record, groups) | {
        "universities": {
            record.short(c): {
                "articles": record.output[c]["articles"],
                "core": record.output[c]["core"],
                "core_pct": share(
                    record.output[c]["core"], record.output[c]["articles"]
                ),
            }
            for c in record.largest(SHOWN)
        },
        "leiden": {
            n: {k: float(v) for k, v in row.items()} for n, row in leiden.items()
        },
        "citing": citing,
        "venues_top5_pct": venues_shares(record, read_csv(tables / "venues.csv")),
        "core_per_staff": staff,
        "leaders": leaders(read_csv(tables / "ranks.csv")),
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Measure Peru's university research.")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    run(OUT, args.out)
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
