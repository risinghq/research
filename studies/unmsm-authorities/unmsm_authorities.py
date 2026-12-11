"""Who governs San Marcos, and how much of the record of it reaches gob.pe.

`offices.csv` is written by hand from the rector's resolutions on gob.pe:
one row per person in one office, each citing the gob.pe id of the norm that
backs it. `register.csv` is the university's gob.pe register cut to id,
number and listing date.

`--fetch` syncs the register into `data/gobpe/unmsm.jsonl`, rewrites
`register.csv`, downloads each cited PDF and fails when a cited person's
name is not in it. A plain run computes the figures from the committed
tables.
"""

import argparse
import csv
import json
import re
import statistics
import sys
import unicodedata

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING

import figures
import gobpe
import httpx2
import pandas as pd


if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence

OUT = Path(__file__).parent
ROOT = OUT.parent.parent
STORE = ROOT / "data" / "gobpe" / "unmsm.jsonl"
PDFS = ROOT / "data" / "gobpe" / "unmsm-pdf"
INSTITUTION = "unmsm"
# A rector's resolution carries its serial and year, "014821-2026-R/UNMSM".
# Most 2020 and 2021 listings give the serial alone, so their year is unknown
# and they stay out of the count.
NUMBER = re.compile(r"N\.?\s*°?\s*(\d{3,6})-(\d{4})")
RECTORAL = ("Resolución Rectoral", "Resolución N")
FIRST = 2022
LATE = 30
TYPOS = 2


@dataclass(frozen=True)
class Office:
    person: str
    office: str
    unit: str
    kind: str
    start: str
    end: str
    norm: int
    note: str


@dataclass(frozen=True)
class Listing:
    id: int
    number: str
    date: str


def read_offices(path: Path) -> list[Office]:
    with path.open(encoding="utf-8") as f:
        return [
            Office(
                row["person"],
                row["office"],
                row["unit"],
                row["kind"],
                row["start"],
                row["end"],
                int(row["norm"]),
                row["note"],
            )
            for row in csv.DictReader(f)
        ]


def read_register(path: Path) -> list[Listing]:
    with path.open(encoding="utf-8") as f:
        return [
            Listing(int(row["id"]), row["number"], row["date"])
            for row in csv.DictReader(f)
        ]


def write_register(norms: Iterable[gobpe.Norm], path: Path) -> None:
    rows = sorted(norms, key=lambda n: (n.date, n.id))
    with path.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f)
        out.writerow(["id", "number", "date"])
        out.writerows([n.id, n.number, n.date] for n in rows)


def plain(text: str) -> str:
    """`text` without accents, in capitals, each run of whitespace one space."""
    bare = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return " ".join(bare.upper().split())


def unbacked(offices: Iterable[Office], texts: Mapping[int, str]) -> list[Office]:
    """The offices whose person is not named in the cited norm's text."""
    return [o for o in offices if plain(o.person) not in plain(texts.get(o.norm, ""))]


def serial(listing: Listing) -> tuple[int, int] | None:
    """A rector's resolution's year and serial; None for any other norm, an
    undated number, or a year after the listing ("010148-2925")."""
    if not listing.number.startswith(RECTORAL):
        return None
    match = NUMBER.search(listing.number)
    if match is None or int(match[2]) > int(listing.date[:4]):
        return None
    return int(match[2]), int(match[1])


def first_listings(register: Iterable[Listing]) -> dict[tuple[int, int], date]:
    """Each rector's resolution and the day gob.pe first listed it; one
    resolution can be listed more than once."""
    first: dict[tuple[int, int], date] = {}
    for listing in register:
        key = serial(listing)
        if key is not None:
            day = date.fromisoformat(listing.date)
            first[key] = min(first.get(key, day), day)
    return first


def coverage(listed: Mapping[tuple[int, int], date]) -> dict[int, dict[str, int]]:
    """Per year, the resolutions on gob.pe and a floor on the number the
    rector issued: the highest serial seen once the `TYPOS` highest, which
    may be mistyped, are set aside."""
    years: dict[int, list[int]] = defaultdict(list)
    for year, number in listed:
        years[year].append(number)
    return {
        y: {"listed": len(numbers), "issued_at_least": sorted(numbers)[-TYPOS - 1]}
        for y, numbers in sorted(years.items())
        if len(numbers) > TYPOS
    }


def lag_floors(listed: Mapping[tuple[int, int], date]) -> dict[tuple[int, int], int]:
    """Days from issue to listing, at least, for each resolution.

    Serials rise with the issue date within a year, so a resolution was issued
    no later than the listing of any later serial that year. The register
    holds mistyped serials: "013300-2026" listed in February, when the rector
    reached 13,300 in October. One such listing would date every lower serial
    to its day, so the bound is the listing of the later serial that is
    `TYPOS + 1`-th to appear, which holds while a year has at most `TYPOS`
    of them."""
    floors: dict[tuple[int, int], int] = {}
    years: dict[int, list[int]] = defaultdict(list)
    for year, number in listed:
        years[year].append(number)
    for year, numbers in years.items():
        earliest: list[date] = []
        for number in sorted(numbers, reverse=True):
            day = listed[year, number]
            bound = min([day, *earliest[TYPOS : TYPOS + 1]])
            floors[year, number] = (day - bound).days
            earliest = sorted([*earliest, day])[: TYPOS + 1]
    return floors


def lag_by_year(floors: Mapping[tuple[int, int], int]) -> dict[int, dict[str, float]]:
    years: dict[int, list[int]] = defaultdict(list)
    for (year, _), days in floors.items():
        years[year].append(days)
    return {
        y: {
            "median_days_at_least": statistics.median(days),
            "late_share_at_least_pct": round(
                100 * sum(d >= LATE for d in days) / len(days), 1
            ),
        }
        for y, days in sorted(years.items())
    }


def held_on(offices: Iterable[Office], day: date) -> list[Office]:
    """The offices someone held on `day`; a blank end is still open."""
    iso = day.isoformat()
    return [o for o in offices if o.start <= iso and (not o.end or iso <= o.end)]


def chart(out: Path, covered: Mapping[int, Mapping[str, int]]) -> None:
    shares = pd.Series(
        {
            str(y): 100 * c["listed"] / c["issued_at_least"]
            for y, c in covered.items()
            if y >= FIRST
        }
    )
    last = shares.index[-1]
    figures.columns(
        out,
        "coverage",
        shares,
        figures.Style(
            f"gob.pe holds {shares[last]:.0f}% of San Marcos's {last} rector's "
            "resolutions",
            "Rector's resolutions listed on gob.pe, as a share of the highest "
            "resolution number seen that year",
            gobpe.SOURCE,
            unit="%",
            decimals=1,
        ),
        figures.Axis("year"),
    )


def run(source: Path, out: Path) -> dict[str, object]:
    """The figures as of the register's last listing."""
    offices = read_offices(source / "offices.csv")
    register = read_register(source / "register.csv")
    as_of = max(date.fromisoformat(r.date) for r in register)
    listed = first_listings(register)
    covered = coverage(listed)
    chart(out, covered)
    current = held_on(offices, as_of)
    result = {
        "as_of": as_of.isoformat(),
        "offices": len(offices),
        "people": len({o.person for o in offices}),
        "cited_norms": len({o.norm for o in offices}),
        "acting_now": [
            {"person": o.person, "office": o.office, "unit": o.unit}
            for o in current
            if o.kind == "acting"
        ],
        "coverage": covered,
        "lag": lag_by_year(lag_floors(listed)),
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def fetch(http: httpx2.Client, out: Path) -> None:
    gobpe.sync(http, INSTITUTION, STORE)
    store = gobpe.read_store(STORE)
    write_register(store.values(), out / "register.csv")
    offices = read_offices(out / "offices.csv")
    texts = {}
    for norm in {o.norm for o in offices}:
        path = gobpe.fetch_pdf(http, store[norm], PDFS)
        texts[norm] = gobpe.pdf_text(path) if path else ""
    missing = unbacked(offices, texts)
    if missing:
        names = "; ".join(f"{o.person} in {o.norm}" for o in missing)
        raise SystemExit(f"not named in the cited norm: {names}")


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Map San Marcos's authorities.")
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument(
        "--fetch", action="store_true", help="sync gob.pe and check every citation"
    )
    args = parser.parse_args(argv)
    if args.fetch:
        with httpx2.Client(
            headers={"user-agent": gobpe.USER_AGENT},
            timeout=60,
            follow_redirects=True,
        ) as http:
            fetch(http, OUT)
    run(OUT, args.out)
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
