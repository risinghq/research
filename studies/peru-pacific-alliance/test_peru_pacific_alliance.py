import json

from typing import TYPE_CHECKING

import httpx2
import peru_pacific_alliance as study


if TYPE_CHECKING:
    from pathlib import Path


# Output per person: Chile doubles from 1990 to 2025. Peru starts at half of
# Chile, falls to a third by 2002, climbs to 60% by 2019 and slips to 50%.
PER_PERSON = {
    "CHL": {1990: 100, 2002: 150, 2013: 180, 2019: 180, 2025: 200},
    "PER": {1990: 50, 2002: 50, 2013: 90, 2019: 108, 2025: 100},
    "COL": {1990: 60, 2002: 60, 2013: 80, 2019: 90, 2025: 110},
    "MEX": {1990: 120, 2002: 130, 2013: 130, 2019: 130, 2025: 110},
}
# Peru's export prices peak in 2011 during the boom and top it in 2024; the
# World Bank has no 2025 value yet.
PRICES = {2005: 80, 2011: 120, 2013: 108, 2024: 145, 2025: None}
INVESTMENT = {2013: 25.3, 2019: 21.0, 2025: 20.4}


def rows(by_country: dict[str, dict[int, float | None]]) -> list[dict[str, object]]:
    return [
        {"countryiso3code": c, "date": str(y), "value": v}
        for c, values in by_country.items()
        for y, v in values.items()
    ]


def answer(request: httpx2.Request) -> httpx2.Response:
    code = request.url.path.split("/")[-1]
    by_code = {
        study.PER_PERSON: PER_PERSON,
        study.GDP: {c: dict.fromkeys(range(1990, 2026), 100) for c in study.COUNTRIES},
        study.POPULATION: {c: {2019: 10, 2025: 10} for c in study.COUNTRIES},
        study.PRICES: dict.fromkeys(study.COUNTRIES, PRICES),
        study.INVESTMENT: dict.fromkeys(study.COUNTRIES, INVESTMENT),
    }
    found = rows(by_code[code])  # type: ignore[arg-type]
    return httpx2.Response(200, json=[{"pages": 1, "total": len(found)}, found])


def test_a_run_charts_how_far_peru_caught_up_and_why(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2024-12-31\n---\n", "utf-8")
    http = httpx2.Client(transport=httpx2.MockTransport(answer))

    numbers = study.run(http, tmp_path)

    assert numbers["last_year"] == 2025
    assert numbers["share_of_chile_pct"]["Peru"] == {  # type: ignore[index]
        "1990": 50.0,
        "2002": 33.3,
        "2013": 50.0,
        "2019": 60.0,
        "2025": 50.0,
    }
    assert numbers["peru_peak_share_of_chile"] == {"year": 2019, "pct": 60.0}
    peru = numbers["per_person_growth_pct_a_year"]["Peru"]  # type: ignore[index]
    assert peru["2019-2025"] == round(((100 / 108) ** (1 / 6) - 1) * 100, 2)
    # From half of Chile to 60% in ten years: about 1.84 points a year faster.
    assert numbers["edge_needed_pts_a_year"]["pts"] == 1.84  # type: ignore[index]

    def title(name: str) -> str:
        chart = json.loads((tmp_path / f"{name}.json").read_text("utf-8"))
        return str(chart["title"])

    assert title("catch-up") == (
        "Peru climbed back to 60% of Chile's output per person by 2019, then slipped"
    )
    assert title("pace") == (
        "Peru grew fastest from 2002 to 2013, and slower than Chile and "
        "Colombia since 2019"
    )
    assert (
        title("prices")
        == "Peru's export prices in 2024 were above their 2011 boom peak"
    )
    assert (
        title("investment") == "Peru invests 20% of its output, down from 25% in 2013"
    )
    assert "data: 2025-12-31" in (tmp_path / "README.md").read_text("utf-8")
