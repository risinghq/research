import json

from typing import TYPE_CHECKING

import bcrp
import httpx2
import peru_potential_growth as study
import pytest


if TYPE_CHECKING:
    from pathlib import Path


def gdp_growth(year: int) -> float:
    """4% a year, flat from 1976 to 1992, 7% in the ten years to 2013 and 2%
    after."""
    if 1976 <= year <= 1992:
        return 0.0
    if 2004 <= year <= 2013:
        return 7.0
    return 2.0 if year > 2013 else 4.0


def levels(growth: float | None) -> list[dict[str, object]]:
    level = 100.0
    periods: list[dict[str, object]] = []
    for year in range(1950, 2026):
        if year > 1950:
            level *= 1 + (gdp_growth(year) if growth is None else growth) / 100
        periods.append({"name": str(year), "values": [str(level)]})
    return periods


def bcrp_answer(request: httpx2.Request) -> httpx2.Response:
    if study.GDP in request.url.path:
        return httpx2.Response(200, json={"periods": levels(None)})
    assert study.POPULATION in request.url.path
    return httpx2.Response(200, json={"periods": levels(1.0)})


def test_a_run_measures_growth_by_decade_and_by_era(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2024-12-31\n---\n", "utf-8")
    client = bcrp.BcrpClient(transport=httpx2.MockTransport(bcrp_answer))

    result = study.run(client, tmp_path)

    assert result["peak_decade"] == {"year": 2013, "pct": 7.0}
    assert result["last_decade_pct"] == 2.0
    # The decade to 1997 holds seven flat years and five at 4%: 1.98% a year.
    assert result["last_slower_decade_before_peak"] == 1997
    eras = result["eras_pct"]
    assert isinstance(eras, dict)
    assert eras["1975-1992"] == 0.0
    assert eras["2019-2025"] == 2.0
    person = result["eras_per_person_pct"]
    assert isinstance(person, dict)
    assert person["2019-2025"] == pytest.approx((1.02 / 1.01 - 1) * 100, abs=0.01)
    bars = json.loads((tmp_path / "estimates.json").read_text("utf-8"))
    assert bars["series"][0]["points"][0] == {"x": "Last ten years, to 2025", "y": 2.0}
    assert "data: 2025-12-31" in (tmp_path / "README.md").read_text("utf-8")
