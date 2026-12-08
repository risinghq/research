"""Fetch the OpenAlex counts this article reads: `output.csv`, `groups.csv`,
`venues.csv` and `articles-by-year.csv`. A full fetch makes about 200
requests."""

import argparse
import csv
import sys

from pathlib import Path
from typing import TYPE_CHECKING

from openalex import OpenAlex


if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

OUT = Path(__file__).parent
WINDOW = "2021-2024"
# OpenAlex dates about a thousand back-issue articles of UNMSM's own journals
# to 2014, which makes that year twice its neighbours for Peru as a whole.
YEARS = range(2015, 2026)
CORE = ",primary_location.source.is_core:true"
PERU = "authorships.institutions.country_code:PE"
VENUES = 20
FOLLOWED = ("UCV", "UNMSM", "PUCP", "UPCH", "Científica")

MEASURES = {
    "articles": "",
    "core": CORE,
    "top10": ",citation_normalized_percentile.is_in_top_10_percent:true",
}


def read_universities(path: Path) -> list[dict[str, str]]:
    """The universities in SUNEDU's register that have an OpenAlex record."""
    with path.open(encoding="utf-8", newline="") as file:
        return [row for row in csv.DictReader(file) if row["openalex"]]


def articles(institutions: str, years: str) -> str:
    return (
        f"authorships.institutions.lineage:{institutions},"
        f"publication_year:{years},type:article"
    )


def output(
    client: OpenAlex, universities: Sequence[Mapping[str, str]]
) -> list[dict[str, object]]:
    """Each university's 2021 to 2024 articles and their subsets.

    One grouped request per measure returns the 200 largest institutions on
    Peruvian articles, foreign co-authors' included, so a small university can
    be missing from it. A missing university is counted on its own for
    articles and core articles; its top-10% count is left empty to stay inside
    the daily budget.
    """
    peru = f"{PERU},type:article,publication_year:{WINDOW}"
    grouped = {
        k: client.groups(peru + f, "authorships.institutions.lineage")
        for k, f in MEASURES.items()
    }
    rows: list[dict[str, object]] = []
    for u in universities:
        row: dict[str, object] = {"code": u["code"]}
        for k, f in MEASURES.items():
            if u["openalex"] in grouped[k]:
                row[k] = grouped[k][u["openalex"]]
            elif k in {"articles", "core"}:
                row[k] = client.count(articles(u["openalex"], WINDOW) + f)
            else:
                row[k] = ""
        rows.append(row)
    return rows


def group_of(university: Mapping[str, str]) -> str:
    if university["licence"] == "denied":
        return "denied"
    return university["management"]


def groups(
    client: OpenAlex, universities: Sequence[Mapping[str, str]]
) -> list[dict[str, object]]:
    """Articles a year by public, licensed private and denied universities,
    and by every Peruvian institution. An article shared by two universities of
    a group counts once for it."""
    span = f"{YEARS[0]}-{YEARS[-1]}"
    filters = {
        name: articles(
            "|".join(u["openalex"] for u in universities if group_of(u) == name), span
        )
        for name in ("public", "private", "denied")
    } | {"Peru": f"{PERU},type:article,publication_year:{span}"}
    rows: list[dict[str, object]] = []
    for name, base in filters.items():
        every = client.groups(base, "publication_year")
        core = client.groups(base + CORE, "publication_year")
        rows += [
            {
                "group": name,
                "year": year,
                "articles": every.get(str(year), 0),
                "core": core.get(str(year), 0),
            }
            for year in YEARS
        ]
    return rows


def venues(
    client: OpenAlex, universities: Sequence[Mapping[str, str]]
) -> list[dict[str, object]]:
    """Of each university's 2021 to 2024 articles, those in the five journals
    it published in most."""
    rows: list[dict[str, object]] = []
    for u in universities:
        top = client.groups(
            articles(u["openalex"], WINDOW) + ",primary_location.source.type:journal",
            "primary_location.source.id",
        )
        rows.append({"code": u["code"], "top5": sum(list(top.values())[:5])})
    return rows


def by_year(
    client: OpenAlex, universities: Sequence[Mapping[str, str]]
) -> list[dict[str, object]]:
    span = f"{YEARS[0]}-{YEARS[-1]}"
    rows: list[dict[str, object]] = []
    for u in universities:
        every = client.groups(articles(u["openalex"], span), "publication_year")
        core = client.groups(articles(u["openalex"], span) + CORE, "publication_year")
        rows += [
            {
                "code": u["code"],
                "year": year,
                "articles": every.get(str(year), 0),
                "core": core.get(str(year), 0),
            }
            for year in YEARS
        ]
    return rows


def largest(
    universities: Sequence[Mapping[str, str]],
    counts: Sequence[Mapping[str, object]],
    n: int,
) -> list[Mapping[str, str]]:
    size = {row["code"]: int(row["articles"]) for row in counts}  # type: ignore[call-overload]
    return sorted(universities, key=lambda u: -size[u["code"]])[:n]


def write(path: Path, rows: Sequence[Mapping[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Fetch the article's OpenAlex counts.")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    universities = read_universities(OUT / "universities.csv")
    client = OpenAlex()
    try:
        counts = output(client, universities)
        write(args.out / "output.csv", counts)
        write(args.out / "groups.csv", groups(client, universities))
        write(
            args.out / "venues.csv",
            venues(client, largest(universities, counts, VENUES)),
        )
        followed = [u for u in universities if u["short"] in FOLLOWED]
        write(args.out / "articles-by-year.csv", by_year(client, followed))
    finally:
        client.close()
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
