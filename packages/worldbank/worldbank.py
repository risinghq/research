"""Reads yearly indicators from the World Bank's World Development Indicators.

The indicators API needs no key. It answers a JSON pair: paging metadata, then
one row per country and year, newest year first, with `null` for a year the
World Bank has no value for.
"""

from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from collections.abc import Sequence

    import httpx2

API = "https://api.worldbank.org/v2/country"
SOURCE = "World Bank, World Development Indicators"
# One page holds every row a few countries over a few decades can have.
PAGE = 2000

type Values = list[tuple[int, float]]


def indicator(
    http: httpx2.Client,
    code: str,
    countries: Sequence[str],
    first: int,
    last: int,
) -> dict[str, Values]:
    """Indicator `code` for each country, by ISO3 code, from year `first` to
    `last`, oldest first. A year with no value is left out."""
    response = http.get(
        f"{API}/{';'.join(countries)}/indicator/{code}",
        params={"format": "json", "per_page": PAGE, "date": f"{first}:{last}"},
    )
    response.raise_for_status()
    meta, rows = response.json()
    if meta["pages"] > 1:
        raise ValueError(f"{code}: {meta['total']} rows do not fit one page")
    found: dict[str, Values] = {country: [] for country in countries}
    for row in rows:
        if row["value"] is not None:
            found[row["countryiso3code"]].append((int(row["date"]), row["value"]))
    return {country: sorted(values) for country, values in found.items()}
