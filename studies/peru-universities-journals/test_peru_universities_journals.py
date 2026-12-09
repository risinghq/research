import csv

from typing import TYPE_CHECKING

import peru_universities_journals as study


if TYPE_CHECKING:
    from pathlib import Path


def write_csv(path: Path, header: str, rows: list[list[object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header.split(","))
        writer.writerows(rows)


def grades(tmp_path: Path) -> study.Grades:
    """Two ranked journals (A always, D only in 2024) and one unranked (C)."""
    write_csv(
        tmp_path / "sjr.csv",
        "source,year,quartile",
        [
            [
                "SA",
                y,
                "Q1",
            ]
            for y in range(2015, 2025)
        ]
        + [["SD", "2024", "Q2"]],
    )
    write_csv(
        tmp_path / "sources.csv",
        "source,journal,type,issn,lists",
        [["SA", "A", "journal", "", ""], ["SC", "C", "journal", "", "scielo"]],
    )
    rows: list[list[object]] = []
    # A and C each year; D joins in 2024. The unranked share (C) falls each
    # year after 2021, steepest in 2024: 60, 50, 40, 10.
    counts = {2021: (4, 6), 2022: (5, 5), 2023: (6, 4), 2024: (8, 1)}
    for y in range(2015, 2025):
        n_a, n_c = counts.get(y, (9, 1))
        n_d = 1 if y == 2024 else 0
        for source, n in (("SA", n_a), ("SC", n_c), ("SD", n_d)):
            for i in range(n):
                rows.append([f"W{y}{source}{i}", str(y), source, "001"])
    write_csv(tmp_path / "articles.csv", "work,year,source,universities", rows)
    return study.Grades(tmp_path)


def test_shares_title(tmp_path: Path) -> None:
    g = grades(tmp_path)
    # In 2024 C carries 1 of 10 articles.
    assert study.shares_title(g) == (
        "The share in unranked journals fell to 10% in 2024"
    )


def test_held_title(tmp_path: Path) -> None:
    g = grades(tmp_path)
    assert study.held_title(g) == (
        "On the 2024 list held fixed, the unranked share fell each year "
        "after 2021, steepest in 2024"
    )


def test_journals_chart_title(tmp_path: Path) -> None:
    g = grades(tmp_path)
    write_csv(
        tmp_path / "journals.csv",
        "source,journal,country,core,peru,articles",
        [["SC", "C", "PE", "False", 10, 20]],
    )
    write_csv(
        tmp_path / "journal-years.csv",
        "source,year,articles,peru",
        [["SC", "2020", 0, 0], ["SC", "2023", 100, 60]],
    )
    chart = study.journals_chart(
        study.read_csv(tmp_path / "journals.csv"),
        study.read_csv(tmp_path / "journal-years.csv"),
        g,
    )
    assert chart["title"] == (
        "Three unranked foreign journals printed 60 Peruvian articles in 2023, "
        "up from almost none"
    )
