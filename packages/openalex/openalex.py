"""Reads OpenAlex, the open catalogue of scholarly works.

OpenAlex works are CC0. Without an API key the requests share a daily budget
of 1,000 calls per address; a free key in `OPENALEX_API_KEY` raises it to
10,000. OpenAlex updates continuously, so a later fetch gives slightly
different counts.
"""

import os

from typing import TYPE_CHECKING, Any

import httpx2


if TYPE_CHECKING:
    from collections.abc import Iterator

BASE_URL = "https://api.openalex.org"
SOURCE = "OpenAlex (CC0)"
# Numbered pages stop at 10,000 results.
PAGE = 200
PAGE_LIMIT = 10_000


def short(url: str) -> str:
    """An entity's short id, such as `W123` from `https://openalex.org/W123`."""
    return url.rsplit("/", 1)[-1]


class OpenAlex:
    def __init__(self, *, transport: httpx2.BaseTransport | None = None) -> None:
        key = os.environ.get("OPENALEX_API_KEY")
        self._http = httpx2.Client(
            base_url=BASE_URL,
            timeout=60,
            transport=transport,
            params={"api_key": key} if key else None,
        )

    def close(self) -> None:
        self._http.close()

    def get(self, path: str, **params: str | int) -> dict[str, Any]:
        response = self._http.get(path, params=params)
        response.raise_for_status()
        body: dict[str, Any] = response.json()
        return body

    def count(self, filters: str) -> int:
        body = self.get("/works", filter=filters, per_page=1, select="id")
        return int(body["meta"]["count"])

    def groups(self, filters: str, by: str) -> dict[str, int]:
        """Counts per group, keyed by the group's short id or value. OpenAlex
        returns at most the 200 largest groups."""
        body = self.get("/works", filter=filters, group_by=by)
        return {short(g["key"]): int(g["count"]) for g in body["group_by"] if g["key"]}

    def sample(self, filters: str, size: int, seed: int) -> list[str]:
        body = self.get(
            "/works", filter=filters, sample=size, seed=seed, per_page=size, select="id"
        )
        return [short(w["id"]) for w in body["results"]]

    def pages(self, filters: str, select: str) -> Iterator[dict[str, Any]]:
        """Every work that matches, 200 a request. Cursor paging needs an API
        key, and numbered pages stop at 10,000 results, so a filter must match
        fewer. Numbered pages under a shared sort can repeat a work at a page
        boundary; the caller drops repeats."""
        page = 1
        while True:
            body = self.get(
                "/works",
                filter=filters,
                select=select,
                per_page=PAGE,
                page=page,
                sort="publication_date",
            )
            total = int(body["meta"]["count"])
            if total > PAGE_LIMIT:
                message = f"{total:,} works match {filters}; pages stop at 10,000"
                raise ValueError(message)
            yield from body["results"]
            if page * PAGE >= total:
                return
            page += 1

    def source(self, source: str) -> dict[str, Any]:
        return self.get(
            f"/sources/{source}", select="display_name,is_core,country_code"
        )
