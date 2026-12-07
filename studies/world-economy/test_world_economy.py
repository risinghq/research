import json

from datetime import date
from typing import TYPE_CHECKING

import httpx2
import world_economy as study


if TYPE_CHECKING:
    from pathlib import Path

    import pytest


MONTHLY = {"UNRATE", *study.US_CPI}
QUARTERLY = {study.DUTIES, study.GOODS_IMPORTS, study.US_GDP, *study.AI_INVESTMENT}
# A market holiday that FRED writes as ".", BBVA's base day, and the last
# days of 2025 and of the data.
DAYS = [
    ("2025-12-31", "50"),
    ("2026-01-01", "."),
    ("2026-02-27", "80"),
    ("2026-12-04", "100"),
]


def fred_rows(code: str) -> list[tuple[str, str]]:
    if code in MONTHLY:
        # BLS has no October 2025, as after the 2025 lapse in appropriations.
        return [
            ("2025-09-01", "100"),
            ("2025-11-01", "100"),
            ("2026-09-01", "102"),
            ("2026-10-01", "103"),
            ("2026-11-01", "103"),
        ]
    if code in QUARTERLY:
        # Duties at 10 and goods imports at 200 give a 5% tariff rate.
        value = {study.DUTIES: "10", study.GOODS_IMPORTS: "200"}.get(code, "2")
        return [("2026-04-01", value), ("2026-07-01", value)]
    return DAYS


def answer(request: httpx2.Request) -> httpx2.Response:
    url = str(request.url)
    if url.startswith(study.FRED):
        code = request.url.params["id"]
        lines = [f"observation_date,{code}", *(f"{d},{v}" for d, v in fred_rows(code))]
        return httpx2.Response(200, text="\n".join(lines))
    if url.startswith(study.EUROSTAT):
        index = {"2026-Q2": 0, "2026-Q3": 1}
        body = {"dimension": {"time": {"category": {"index": index}}}}
        return httpx2.Response(200, json={**body, "value": {"0": 0.7, "1": 0.4}})
    if "/YC/" in url:
        rows = ["2025-12-31,3.1", "2026-02-27,3.3", "2026-12-04,3.6"]
    else:
        rows = ["2026-09,2.1", "2026-10,2.0"]
    return httpx2.Response(200, text="\n".join(["TIME_PERIOD,OBS_VALUE", *rows]))


def test_a_run_charts_the_world_economy_on_shared_periods(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2026-01-01\n---\n", "utf-8")
    http = httpx2.Client(transport=httpx2.MockTransport(answer))

    study.run(http, tmp_path, date(2026, 12, 7))

    numbers = json.loads((tmp_path / "numbers.json").read_text("utf-8"))
    assert numbers["diesel_usd_per_barrel"]["latest"] == {
        "period": "2026-12-04",
        "value": 4200,
    }
    assert numbers["tariff_rate_pct"] == {"2026-Q2": 5.0, "2026-Q3": 5.0}
    assert numbers["us_inflation_pct"]["All items"] == {
        "2026-09": 2.0,
        "2026-10": None,
        "2026-11": 3.0,
    }
    assert numbers["stocks_rebased"]["S&P 500"]["latest"]["value"] == 125.0
    assert numbers["gdp_growth_pct"]["Euro area"] == {"2026-Q3": 0.4}
    for name in ("energy", "unemployment", "us-inflation", "yields", "gdp"):
        chart = json.loads((tmp_path / f"{name}.json").read_text("utf-8"))
        xs = {tuple(p["x"] for p in s["points"]) for s in chart["series"]}
        assert len(xs) == 1, name
    assert "data: 2026-11-01" in (tmp_path / "README.md").read_text("utf-8")


def test_fred_retries_the_404_it_answers_when_throttling(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(study, "PAUSES", (0, 0))
    answers = iter(
        [httpx2.Response(404), httpx2.Response(200, text="d,X\n2026-01-01,1")]
    )
    http = httpx2.Client(transport=httpx2.MockTransport(lambda _: next(answers)))

    assert study.fred(http, "X", "2026-01-01") == [("2026-01-01", 1.0)]
