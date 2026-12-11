"""Reads a public body's legal norms from gob.pe.

Each institution on gob.pe has a register at
`/institucion/<slug>/normas-legales`: 25 norms per page, newest first, paged
with `sheet=N`. A norm has a number ("Resolución Rectoral N.° 013152-2026-R/
UNMSM"), a one-line summary, a date and usually one PDF on
`cdn.www.gob.pe`. The register takes no page-size parameter and its `term`
filter does not narrow the list, so a full read walks every page. The listing
date is the one the institution enters, which is the norm's date or the day
it uploads it; the PDF holds the signing date.

The register is a plain HTML page and the PDFs are public; neither needs a
browser.
"""

import json

from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from typing import TYPE_CHECKING

from pypdf import PdfReader


if TYPE_CHECKING:
    from pathlib import Path

    import httpx2

BASE_URL = "https://www.gob.pe"
SOURCE = "gob.pe, Normas y documentos legales"
USER_AGENT = "risinghq-research (+https://github.com/risinghq/research)"
_ITEM = "p-filter-item-"


@dataclass(frozen=True)
class Norm:
    id: int
    number: str
    summary: str
    date: str
    page: str
    pdf: str | None


class _Register(HTMLParser):
    """Collects the norms of one register page and its last page number."""

    def __init__(self) -> None:
        super().__init__()
        self.norms: list[Norm] = []
        self.last = 1
        self._card: dict[str, str] | None = None
        self._field: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        href = a.get("href", "")
        if "sheet=" in href:
            sheet = href.split("sheet=", 1)[1].split("&", 1)[0]
            if sheet.isdigit():
                self.last = max(self.last, int(sheet))
        if tag == "a" and a.get("aria-labelledby", "").startswith(_ITEM):
            self._flush()
            self._card = {"page": BASE_URL + href, "number": "", "summary": ""}
            self._field = "number"
        elif self._card is None:
            return
        elif tag == "p" and "font-bold" in a.get("class", ""):
            self._field = "summary"
        elif tag == "time":
            self._card["date"] = a.get("datetime", "")[:10]
        elif tag == "a" and "download" in a.get("class", "").split():
            self._card.setdefault("pdf", href)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"a", "p"}:
            self._field = None

    def handle_data(self, data: str) -> None:
        if self._card is not None and self._field is not None:
            self._card[self._field] += data

    def close(self) -> None:
        super().close()
        self._flush()

    def _flush(self) -> None:
        card, self._card = self._card, None
        if card is None:
            return
        self.norms.append(
            Norm(
                id=int(card["page"].rsplit("/", 1)[1].split("-", 1)[0]),
                number=" ".join(card["number"].split()),
                summary=" ".join(card["summary"].split()),
                date=card.get("date", ""),
                page=card["page"],
                pdf=card.get("pdf"),
            )
        )


def parse_register(html: str) -> tuple[list[Norm], int]:
    """The norms on one register page, and the register's last page number."""
    parser = _Register()
    parser.feed(html)
    parser.close()
    return parser.norms, parser.last


def fetch_register(http: httpx2.Client, institution: str, sheet: int) -> str:
    answer = http.get(
        f"{BASE_URL}/institucion/{institution}/normas-legales",
        params={"sheet": sheet, "sort_by": "recent"},
    )
    answer.raise_for_status()
    return answer.text


def read_store(path: Path) -> dict[int, Norm]:
    if not path.exists():
        return {}
    norms = (Norm(**json.loads(line)) for line in path.read_text().splitlines())
    return {norm.id: norm for norm in norms}


def sync(
    http: httpx2.Client, institution: str, path: Path, *, full: bool = False
) -> list[Norm]:
    """Adds the norms the store at `path` lacks and returns the new ones.

    Pages run newest first, so an update stops at the first page that adds
    nothing; `full` walks every page, for a first read or one cut short. Each
    page is stored as it arrives. A norm published during the walk shifts
    later pages by one; the store keys on the gob.pe id, so a repeat is
    skipped."""
    known = read_store(path)
    added: list[Norm] = []
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet, last = 1, 1
    while sheet <= last:
        norms, last = parse_register(fetch_register(http, institution, sheet))
        new = [norm for norm in norms if norm.id not in known]
        if not new and not full:
            break
        with path.open("a") as store:
            for norm in new:
                known[norm.id] = norm
                store.write(json.dumps(asdict(norm), ensure_ascii=False) + "\n")
        added += new
        sheet += 1
    return added


def fetch_pdf(http: httpx2.Client, norm: Norm, folder: Path) -> Path | None:
    """The norm's PDF under `folder` as `<id>.pdf`, downloaded once."""
    if norm.pdf is None:
        return None
    target = folder / f"{norm.id}.pdf"
    if not target.exists():
        answer = http.get(norm.pdf)
        answer.raise_for_status()
        folder.mkdir(parents=True, exist_ok=True)
        target.write_bytes(answer.content)
    return target


def pdf_text(path: Path) -> str:
    """The text of a norm's PDF, each run of whitespace one space.

    The PDFs are born digital, so the text layer holds the words; a line
    break can fall inside a name."""
    pages = (page.extract_text() or "" for page in PdfReader(path).pages)
    return " ".join(" ".join(pages).split())
