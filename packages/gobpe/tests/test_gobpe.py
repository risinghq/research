import json

from typing import TYPE_CHECKING

import gobpe
import httpx2


if TYPE_CHECKING:
    from pathlib import Path

# A register page cut to its markup: one featured card, which carries no
# item label and is not part of the list, two listed norms and the pager.
FEATURED = """
<h3><a class="text-primary card__mock" href="/institucion/unmsm/normas-legales/1-001227-2026-r-unmsm">Resolución Rectoral N.° 001227-2026-R/UNMSM</a></h3>
<time datetime="2026-02-06 00:00:00.000">6 de febrero de 2026</time>
<a class="btn btn--secondary download md:w-auto" href="https://cdn.www.gob.pe/f/1.pdf">Descargar</a>
"""


def card(gid: int, number: str, summary: str, date: str, pdf: bool = True) -> str:
    download = (
        f'<a class="btn btn--secondary download md:w-auto" '
        f'href="https://cdn.www.gob.pe/f/{gid}.pdf"><span>Descargar</span></a>'
    )
    return f"""
<div class="row"><div class="flex items-center">
<a class="mb-2 block text-primary text-xl font-bold card__mock mr-10"
 aria-labelledby="p-filter-item-9{gid}"
 href="/institucion/unmsm/normas-legales/{gid}-{number.lower()}">
 Resolución Rectoral N.° {number}</a></div>
<p class="relative font-bold text-gray-800">{summary}</p>
<div class="relative z-10" id="p-filter-item-9{gid}">1º {summary} ...</div>
<time class="block" datetime="{date} 00:00:00.000">fecha</time>
{download if pdf else ""}
<a aria-hidden="true" href="/institucion/unmsm/normas-legales/{gid}-x">Leer más</a>
</div>"""


def page(*cards: str, last: int) -> str:
    pager = "".join(
        f'<a href="/institucion/unmsm/normas-legales?sheet={n}&amp;sort_by=recent">{n}</a>'
        for n in (1, 2, last)
    )
    return FEATURED + "".join(cards) + pager


def test_parse_register_reads_listed_norms_and_the_last_page() -> None:
    html = page(
        card(
            8918101,
            "014821-2026-UNMSM",
            "Aprobar la  COMISIÓN\n de vacancia",
            "2026-12-11",
        ),
        card(
            8766015, "013152-2026-UNMSM", "Designar a ISMELDA", "2026-10-28", pdf=False
        ),
        last=222,
    )

    norms, last = gobpe.parse_register(html)

    assert last == 222
    assert norms == [
        gobpe.Norm(
            id=8918101,
            number="Resolución Rectoral N.° 014821-2026-UNMSM",
            summary="Aprobar la COMISIÓN de vacancia",
            date="2026-12-11",
            page="https://www.gob.pe/institucion/unmsm/normas-legales/8918101-014821-2026-unmsm",
            pdf="https://cdn.www.gob.pe/f/8918101.pdf",
        ),
        gobpe.Norm(
            id=8766015,
            number="Resolución Rectoral N.° 013152-2026-UNMSM",
            summary="Designar a ISMELDA",
            date="2026-10-28",
            page="https://www.gob.pe/institucion/unmsm/normas-legales/8766015-013152-2026-unmsm",
            pdf=None,
        ),
    ]


def register(pages: dict[int, str]) -> tuple[httpx2.Client, list[int]]:
    asked: list[int] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        sheet = int(request.url.params["sheet"])
        asked.append(sheet)
        return httpx2.Response(200, text=pages[sheet])

    return httpx2.Client(transport=httpx2.MockTransport(handler)), asked


def test_sync_stops_at_the_first_page_with_nothing_new(tmp_path: Path) -> None:
    store = tmp_path / "unmsm.jsonl"
    pages = {
        1: page(card(3, "000003-2026-R", "c", "2026-12-03"), last=3),
        2: page(card(2, "000002-2026-R", "b", "2026-12-02"), last=3),
        3: page(card(1, "000001-2026-R", "a", "2026-12-01"), last=3),
    }
    http, asked = register(pages)

    first = gobpe.sync(http, "unmsm", store)
    pages[1] = page(card(4, "000004-2026-R", "d", "2026-12-04"), last=4)
    pages[2] = page(card(3, "000003-2026-R", "c", "2026-12-03"), last=4)
    asked.clear()
    second = gobpe.sync(http, "unmsm", store)

    assert [n.id for n in first] == [3, 2, 1]
    assert [n.id for n in second] == [4]
    assert asked == [1, 2]
    lines = [json.loads(line)["id"] for line in store.read_text().splitlines()]
    assert lines == [3, 2, 1, 4]


def test_full_sync_walks_past_known_pages(tmp_path: Path) -> None:
    store = tmp_path / "unmsm.jsonl"
    pages = {
        1: page(card(3, "000003-2026-R", "c", "2026-12-03"), last=3),
        2: page(card(2, "000002-2026-R", "b", "2026-12-02"), last=3),
        3: page(card(1, "000001-2026-R", "a", "2026-12-01"), last=3),
    }
    norm, _ = gobpe.parse_register(pages[1])
    store.write_text(json.dumps(norm[0].__dict__) + "\n")
    http, asked = register(pages)

    added = gobpe.sync(http, "unmsm", store, full=True)

    assert asked == [1, 2, 3]
    assert [n.id for n in added] == [2, 1]
