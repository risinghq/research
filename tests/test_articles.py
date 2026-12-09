import re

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


def test_front_matter_is_one_key_value_per_line() -> None:
    """research.rising.sh reads each front matter line as `key: value`."""
    found = []
    for readme in sorted(STUDIES.glob("*/README.md")):
        lines = readme.read_text().splitlines()
        end = lines.index("---", 1)

        found += [
            f"{readme.relative_to(STUDIES)}:{number}"
            for number, line in enumerate(lines[1:end], 2)
            if not re.fullmatch(r"[a-z]+: .+", line)
        ]

    assert found == []
