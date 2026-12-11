import httpx2
import pytest
import worldbank


def page(rows: list[dict[str, object]], pages: int = 1) -> list[object]:
    return [{"pages": pages, "total": len(rows)}, rows]


def row(country: str, year: str, value: float | None) -> dict[str, object]:
    return {"countryiso3code": country, "date": year, "value": value}


def test_an_indicator_is_oldest_first_by_country_without_empty_years() -> None:
    rows = [
        row("PER", "2025", None),
        row("PER", "2024", 6732.5),
        row("PER", "2023", 6650.0),
        row("CHL", "2024", 14617.0),
    ]
    seen: list[str] = []

    def answer(request: httpx2.Request) -> httpx2.Response:
        seen.append(str(request.url))
        return httpx2.Response(200, json=page(rows))

    http = httpx2.Client(transport=httpx2.MockTransport(answer))

    values = worldbank.indicator(http, "NY.GDP.PCAP.KD", ["PER", "CHL"], 2023, 2025)

    assert values == {
        "PER": [(2023, 6650.0), (2024, 6732.5)],
        "CHL": [(2024, 14617.0)],
    }
    assert "/PER;CHL/indicator/NY.GDP.PCAP.KD?" in seen[0]
    assert "date=2023%3A2025" in seen[0]


def test_an_answer_longer_than_one_page_raises() -> None:
    answer = httpx2.Response(200, json=page([], pages=2))
    http = httpx2.Client(transport=httpx2.MockTransport(lambda _: answer))

    with pytest.raises(ValueError, match="one page"):
        worldbank.indicator(http, "SP.POP.TOTL", ["PER"], 1990, 2025)
