from typing import TYPE_CHECKING

import scimago


if TYPE_CHECKING:
    from pathlib import Path


def test_match_finds_a_journal_by_any_issn_in_each_listed_year(tmp_path: Path) -> None:
    saved = tmp_path / "sjr-2024.csv"
    saved.write_text(
        'Rank;Title;Issn;"SJR Best Quartile"\n'
        '1;"Journal A";"15701234, 1234567X";Q1\n'
        '2;"Journal B";"20000001";-\n',
        encoding="utf-8",
    )
    quartiles = {2023: {}, 2024: scimago.read_quartiles(saved)}
    sources = [
        {"source": "S1", "issn": "0000-0000 1234-567x"},
        {"source": "S2", "issn": "2000-0001"},
        {"source": "S3", "issn": ""},
    ]

    rows = scimago.match(sources, quartiles)

    assert rows == [
        {"source": "S1", "year": 2024, "quartile": "Q1"},
        {"source": "S2", "year": 2024, "quartile": scimago.NO_QUARTILE},
    ]
