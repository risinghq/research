"""Reads SCImago Journal Rank's yearly journal lists.

SCImago builds SJR from Scopus and asks to be cited as the source. Its lists
sit behind a browser check, so each is saved by hand from `list_url(year)` as
`sjr-YEAR.csv`: semicolon-separated, one journal a row, its ISSNs in one
comma-separated cell.
"""

import csv

from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from pathlib import Path

SOURCE = "SCImago Journal Rank"
SITE = "https://www.scimagojr.com"
# SJR prints this for a journal it lists without a quartile.
NO_QUARTILE = "-"


def list_url(year: int) -> str:
    return f"{SITE}/journalrank.php?out=xls&year={year}"


def bare(issn: str) -> str:
    return issn.replace("-", "").strip().upper()


def read_quartiles(path: Path) -> dict[str, str]:
    """Each ISSN in one year's list, with its best quartile."""
    quartiles: dict[str, str] = {}
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file, delimiter=";"):
            for issn in row["Issn"].split(","):
                if bare(issn):
                    quartiles[bare(issn)] = row["SJR Best Quartile"]
    return quartiles


def match(
    sources: Iterable[Mapping[str, str]], quartiles: Mapping[int, Mapping[str, str]]
) -> list[dict[str, object]]:
    """A row per journal and year that SJR lists, matched on any of the
    journal's space-separated ISSNs in `source["issn"]`."""
    rows: list[dict[str, object]] = []
    for source in sources:
        issns = [bare(i) for i in source["issn"].split()]
        for year, listed in quartiles.items():
            found = next((listed[i] for i in issns if i in listed), None)
            if found is not None:
                rows.append(
                    {"source": source["source"], "year": year, "quartile": found}
                )
    return rows
