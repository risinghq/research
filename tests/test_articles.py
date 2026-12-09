from pathlib import Path


STUDIES = Path(__file__).resolve().parent.parent / "studies"


def test_no_article_uses_an_em_dash() -> None:
    found = [
        f"{readme.relative_to(STUDIES)}:{number}"
        for readme in sorted(STUDIES.glob("*/README.md"))
        for number, line in enumerate(readme.read_text().splitlines(), 1)
        if "\N{EM DASH}" in line
    ]

    assert found == []
