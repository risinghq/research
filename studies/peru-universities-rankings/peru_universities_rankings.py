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
OPENALEX = "OpenAlex, fetched 2026-11-21 (CC0)"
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
    record = Record(OUT)
    groups = read_csv(OUT / "groups.csv")
    staff = per_staff(record, read_csv(OUT / "staff.csv"))
    charts = {
        "growth": growth_chart(groups),
        "articles": followed_chart(record, read_csv(OUT / "articles-by-year.csv")),
        "concentration": concentration_chart(record),
        "core-share": core_share_chart(record),
        "per-staff": staff_chart(staff),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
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
        "core_per_staff": staff,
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
