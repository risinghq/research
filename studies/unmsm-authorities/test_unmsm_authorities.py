import csv
import json

from typing import TYPE_CHECKING

import unmsm_authorities as study


if TYPE_CHECKING:
    from pathlib import Path


def write_csv(path: Path, header: str, rows: list[list[object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header.split(","))
        writer.writerows(rows)


def rr(number: str) -> str:
    return f"Resolución Rectoral N.° {number}-R/UNMSM"


def test_run(tmp_path: Path) -> None:
    write_csv(
        tmp_path / "offices.csv",
        "person,office,unit,kind,start,end,norm,note",
        [
            [
                "Ana Pérez",
                "Rector",
                "University",
                "elected",
                "2021-07-26",
                "2026-07-25",
                1,
                "",
            ],
            ["Ana Pérez", "Rector", "University", "acting", "2026-07-26", "", 2, ""],
            [
                "Luis Díaz",
                "Dean",
                "Faculty of Letters",
                "acting",
                "2026-10-01",
                "2026-11-01",
                3,
                "",
            ],
        ],
    )
    write_csv(
        tmp_path / "register.csv",
        "id,number,date",
        [
            [1, rr("000010-2026"), "2026-06-01"],
            [2, rr("000020-2026"), "2026-01-10"],
            [3, rr("000030-2026"), "2026-01-20"],
            [4, rr("000040-2026"), "2026-01-30"],
            # Mistyped: serial 900 was not reached by New Year's Day.
            [5, rr("000900-2026"), "2026-01-01"],
            # Mistyped year.
            [6, rr("010148-2925"), "2026-02-01"],
            # Listed again; the first listing counts.
            [7, rr("000010-2026"), "2026-07-01"],
            [8, "Resolución Decanal N.° 000050-2026-D", "2026-12-01"],
        ],
    )

    result = study.run(tmp_path, tmp_path)

    assert result["as_of"] == "2026-12-01"
    assert result["acting_now"] == [
        {"person": "Ana Pérez", "office": "Rector", "unit": "University"}
    ]
    # The two highest serials may be typos, so 30 is the floor.
    assert result["coverage"] == {2026: {"listed": 5, "issued_at_least": 30}}
    # Serial 10 waited at least until 30, the third later serial to be
    # listed, on 20 January: 132 days. The typo 900 alone would say 151.
    assert result["lag"] == {
        2026: {"median_days_at_least": 0, "late_share_at_least_pct": 20.0}
    }
    written = json.loads((tmp_path / "numbers.json").read_text(encoding="utf-8"))
    assert written["people"] == 2
    assert (tmp_path / "coverage.json").exists()


def test_unbacked_ignores_accents_case_and_line_breaks() -> None:
    office = study.Office(
        "José Núñez",
        "Dean",
        "Faculty of Letters",
        "elected",
        "2025-06-17",
        "2029-06-17",
        7,
        "",
    )
    texts = {7: "designar al doctor JOSE\nNUNEZ como decano"}
    assert study.unbacked([office], texts) == []
    assert study.unbacked([office], {7: "designar a otra persona"}) == [office]


def test_every_cited_norm_is_in_the_register() -> None:
    offices = study.read_offices(study.OUT / "offices.csv")
    ids = {r.id for r in study.read_register(study.OUT / "register.csv")}
    assert {o.norm for o in offices} <= ids
