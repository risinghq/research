"""Fetch the files this article reads.

`openalex` writes `journals.csv`, `journal-years.csv` and `citing.csv`, about
200 requests. `articles` writes `articles.csv`, `sources.csv` and
`grades-by-year.csv`, about 300 requests a four-year window. `sjr FOLDER`
grades the journals in `sources.csv` from SCImago lists saved by hand into
FOLDER, and writes `sjr.csv`.

The register and each university's article counts come from the rankings
article's folder.
"""

import argparse
import calendar
import csv
import sys

from pathlib import Path
from typing import TYPE_CHECKING, Any

import scimago

from openalex import OpenAlex, short


if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

OUT = Path(__file__).parent
REGISTER = OUT.parent / "peru-universities-rankings"
WINDOW = "2021-2024"
# The series start in 2015; see the rankings article on 2014.
YEARS = range(2015, 2026)
GRADED = range(2021, 2025)
MONTHS = [(year, month) for year in GRADED for month in range(1, 13)]
CORE = ",primary_location.source.is_core:true"
PERU = "authorships.institutions.country_code:PE"
# `cites:` takes at most 100 ids, so each sample is one request.
SAMPLE = 100
SEEDS = (1, 2, 3)
CITED = 10
JOURNALS = 10


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def write(path: Path, rows: Sequence[Mapping[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_universities() -> list[dict[str, str]]:
    """The universities in SUNEDU's register that have an OpenAlex record."""
    return [u for u in read_csv(REGISTER / "universities.csv") if u["openalex"]]


def articles(institutions: str, years: str) -> str:
    return (
        f"authorships.institutions.lineage:{institutions},"
        f"publication_year:{years},type:article"
    )


def journals(client: OpenAlex) -> list[dict[str, object]]:
    """The journals with most 2021 to 2024 Peruvian articles, with every
    article each published in those years."""
    peru = f"{PERU},type:article,publication_year:{WINDOW}"
    top = client.groups(
        peru + ",primary_location.source.type:journal", "primary_location.source.id"
    )
    rows: list[dict[str, object]] = []
    for source, count in list(top.items())[:JOURNALS]:
        info = client.source(source)
        total = client.count(
            f"primary_location.source.id:{source},type:article,publication_year:{WINDOW}"
        )
        rows.append(
            {
                "source": source,
                "journal": info["display_name"],
                "country": info["country_code"] or "",
                "core": info["is_core"],
                "peru": count,
                "articles": total,
            }
        )
    return rows


def journal_years(client: OpenAlex, sources: Sequence[str]) -> list[dict[str, object]]:
    """Articles a year in each journal, and those with a Peruvian author."""
    rows: list[dict[str, object]] = []
    span = f"{YEARS[0]}-{YEARS[-1]}"
    for source in sources:
        base = (
            f"primary_location.source.id:{source},type:article,publication_year:{span}"
        )
        every = client.groups(base, "publication_year")
        peru = client.groups(base + f",{PERU}", "publication_year")
        rows += [
            {
                "source": source,
                "year": year,
                "articles": every.get(str(year), 0),
                "peru": peru.get(str(year), 0),
            }
            for year in YEARS
        ]
    return rows


def citing(
    client: OpenAlex, universities: Sequence[Mapping[str, str]]
) -> list[dict[str, object]]:
    """Who cites a random sample of each university's articles, one row per
    seed."""
    rows: list[dict[str, object]] = []
    for u in universities:
        institution = u["openalex"]
        for seed in SEEDS:
            ids = client.sample(articles(institution, WINDOW), SAMPLE, seed)
            cites = "cites:" + "|".join(ids)
            rows.append(
                {
                    "code": u["code"],
                    "seed": seed,
                    "sampled": len(ids),
                    "citing": client.count(cites),
                    "core": client.count(cites + CORE),
                    "dissertation": client.count(cites + ",type:dissertation"),
                    "same": client.count(
                        cites + f",authorships.institutions.lineage:{institution}"
                    ),
                }
            )
    return rows


def largest(universities: Sequence[Mapping[str, str]], n: int) -> list[dict[str, str]]:
    """The `n` universities with most 2021 to 2024 articles in the rankings
    article's `output.csv`."""
    size = {r["code"]: int(r["articles"]) for r in read_csv(REGISTER / "output.csv")}
    return sorted(
        (dict(u) for u in universities if u["code"] in size),
        key=lambda u: -size[u["code"]],
    )[:n]


def every_article(
    client: OpenAlex,
    universities: Sequence[Mapping[str, str]],
    months: Sequence[tuple[int, int]] = MONTHS,
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Every Peruvian article of `months` with its journal and the register's
    universities that sign it, and each journal with its ISSNs and the national
    lists OpenAlex records for it. Fetched a month at a time to stay under the
    10,000-result limit of numbered pages."""
    codes = {u["openalex"]: u["code"] for u in universities}
    works: dict[str, dict[str, object]] = {}
    sources: dict[str, dict[str, object]] = {}
    for year, month in months:
        last = calendar.monthrange(year, month)[1]
        filters = (
            f"{PERU},type:article,from_publication_date:{year}-{month:02}-01,"
            f"to_publication_date:{year}-{month:02}-{last}"
        )
        for work in client.pages(
            filters, "id,publication_year,primary_location,authorships"
        ):
            article, source = describe(work, codes)
            works[str(article["work"])] = article
            if source and source["source"] not in sources:
                sources[str(source["source"])] = source
    return list(works.values()), sorted(
        sources.values(), key=lambda s: str(s["source"])
    )


def describe(
    work: Mapping[str, Any], codes: Mapping[str, str]
) -> tuple[dict[str, object], dict[str, object] | None]:
    """One article's row, and its journal's row when it has a journal."""
    source = (work.get("primary_location") or {}).get("source") or {}
    key = short(str(source.get("id") or ""))
    signed = {
        codes[short(s)]
        for a in work["authorships"]
        for i in a["institutions"]
        for s in i.get("lineage") or []
        if short(s) in codes
    }
    article: dict[str, object] = {
        "work": short(work["id"]),
        "year": work["publication_year"],
        "source": key,
        "universities": " ".join(sorted(signed)),
    }
    if not key:
        return article, None
    return article, {
        "source": key,
        "journal": source.get("display_name") or "",
        "type": source.get("type") or "",
        "issn": " ".join(source.get("issn") or []),
        "lists": " ".join(sorted(source.get("listed_in") or [])),
    }


def grades_by_year(client: OpenAlex) -> list[dict[str, object]]:
    """Peruvian articles a year, and those in journals at level 1 or 2 and at
    level 2 of the Norwegian register, as OpenAlex lists the journals today."""
    span = f"{YEARS[0]}-{YEARS[-1]}"
    base = f"{PERU},type:article,publication_year:{span}"
    listed = ",primary_location.source.listed_in:"
    every = client.groups(base, "publication_year")
    level1 = client.groups(base + listed + "norway-1|norway-2", "publication_year")
    level2 = client.groups(base + listed + "norway-2", "publication_year")
    return [
        {
            "year": year,
            "articles": every.get(str(year), 0),
            "norway_1_or_2": level1.get(str(year), 0),
            "norway_2": level2.get(str(year), 0),
        }
        for year in YEARS
    ]


def fetch_openalex(out: Path) -> None:
    client = OpenAlex()
    try:
        top = journals(client)
        write(out / "journals.csv", top)
        write(
            out / "journal-years.csv",
            journal_years(client, [str(row["source"]) for row in top[:3]]),
        )
        write(out / "citing.csv", citing(client, largest(read_universities(), CITED)))
    finally:
        client.close()


def fetch_articles(out: Path) -> None:
    client = OpenAlex()
    try:
        write(out / "grades-by-year.csv", grades_by_year(client))
        works, sources = every_article(client, read_universities())
        write(out / "articles.csv", works)
        write(out / "sources.csv", sources)
    finally:
        client.close()


def grade(out: Path, lists: Path) -> None:
    quartiles = {y: scimago.read_quartiles(lists / f"sjr-{y}.csv") for y in GRADED}
    rows = scimago.match(read_csv(out / "sources.csv"), quartiles)
    with (out / "sjr.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file, fieldnames=["source", "year", "quartile"], lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)
    sys.stdout.write(f"matched {len({r['source'] for r in rows})} journals\n")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Fetch the journals article's data.")
    parser.add_argument("--out", type=Path, default=OUT)
    step = parser.add_subparsers(dest="step", required=True)
    step.add_parser("openalex", help="top journals and citing samples")
    step.add_parser("articles", help="every graded-window article and its journal")
    sjr = step.add_parser("sjr", help="grade the journals from saved SJR lists")
    sjr.add_argument("lists", type=Path, help="folder with sjr-YEAR.csv files")
    args = parser.parse_args(argv)
    if args.step == "openalex":
        fetch_openalex(args.out)
    elif args.step == "articles":
        fetch_articles(args.out)
    else:
        grade(args.out, args.lists)
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
