import httpx2
import openalex
import pytest


def works(total: int, served: list[int]) -> openalex.OpenAlex:
    """A client over `total` works whose pages record the page numbers they
    serve in `served`."""

    def answer(request: httpx2.Request) -> httpx2.Response:
        page = int(request.url.params["page"])
        served.append(page)
        first = (page - 1) * openalex.PAGE
        ids = range(first, min(first + openalex.PAGE, total))
        return httpx2.Response(
            200,
            json={
                "meta": {"count": total},
                "results": [{"id": f"https://openalex.org/W{i}"} for i in ids],
            },
        )

    return openalex.OpenAlex(transport=httpx2.MockTransport(answer))


def test_pages_yields_every_work_and_stops_at_the_last_page() -> None:
    served: list[int] = []
    client = works(450, served)

    found = [w["id"] for w in client.pages("type:article", "id")]

    assert len(found) == 450
    assert served == [1, 2, 3]


def test_pages_refuses_a_filter_past_the_numbered_page_limit() -> None:
    client = works(openalex.PAGE_LIMIT + 1, [])

    with pytest.raises(ValueError, match="pages stop at 10,000"):
        next(client.pages("type:article", "id"))


def test_groups_keys_by_short_id_and_drops_the_unknown_group() -> None:
    def answer(request: httpx2.Request) -> httpx2.Response:
        assert request.url.params["group_by"] == "primary_location.source.id"
        return httpx2.Response(
            200,
            json={
                "group_by": [
                    {"key": "https://openalex.org/S1", "count": 5},
                    {"key": "", "count": 2},
                ]
            },
        )

    client = openalex.OpenAlex(transport=httpx2.MockTransport(answer))

    assert client.groups("type:article", "primary_location.source.id") == {"S1": 5}
