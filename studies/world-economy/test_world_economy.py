import json

from datetime import date
from typing import TYPE_CHECKING

import fred
import httpx2
import world_economy as study


if TYPE_CHECKING:
    from pathlib import Path


# A day a year before the last, the last day of 2025, a market holiday that
# FRED writes as ".", and two later days.
DAYS = [
    ("2025-12-04", "120"),
    ("2025-12-31", "50"),
    ("2026-01-01", "."),
    ("2026-02-27", "80"),
    ("2026-12-04", "100"),
]
# BLS has no October 2025, as after the 2025 lapse in appropriations, and has
# not yet published November 2026, which the ECB has.
MONTHS = [
    ("2025-09-01", "100"),
    ("2025-11-01", "100"),
    ("2026-09-01", "102"),
    ("2026-10-01", "103"),
]


def answer(request: httpx2.Request) -> httpx2.Response:
    if str(request.url).startswith(fred.CSV):
        code = request.url.params["id"]
        rows = MONTHS if code in study.US_CPI else DAYS
        lines = [f"observation_date,{code}", *(f"{d},{v}" for d, v in rows)]
        return httpx2.Response(200, text="\n".join(lines))
    if "/YC/" in str(request.url):
        ecb = ["2025-12-31,3.1", "2026-02-27,3.3", "2026-12-04,3.6"]
    else:
        ecb = ["2026-09,2.1", "2026-10,2.0", "2026-11,1.9"]
    return httpx2.Response(200, text="\n".join(["TIME_PERIOD,OBS_VALUE", *ecb]))


def test_a_run_charts_inflation_yields_and_the_dollar(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2026-01-01\n---\n", "utf-8")
    http = httpx2.Client(transport=httpx2.MockTransport(answer))

    numbers = study.run(http, tmp_path, date(2026, 12, 7))

    assert numbers["inflation_pct"] == {
        "United States": {"2026-09": 2.0, "2026-10": None, "2026-11": None},
        "Euro area": {"2026-09": 2.1, "2026-10": 2.0, "2026-11": 1.9},
    }
    assert numbers["broad_dollar"] == {
        "latest": {"period": "2026-12-04", "value": 100.0},
        "end_of_last_year": 50.0,
        "peak_this_year": {"period": "2026-12-04", "value": 100.0},
    }
    titles = {
        name: json.loads((tmp_path / f"{name}.json").read_text("utf-8"))["title"]
        for name in ("inflation", "yields", "dollar")
    }
    assert titles == {
        "inflation": "Inflation in the US and the euro area peaked no higher than "
        "2.1% in 2026",
        "yields": "The US 30-year yield rose 50.00 points in 2026",
        "dollar": "The dollar gained 100.0% against 26 currencies in 2026, "
        "still below its level a year before",
    }
    for name in ("inflation", "yields"):
        chart = json.loads((tmp_path / f"{name}.json").read_text("utf-8"))
        xs = {tuple(p["x"] for p in s["points"]) for s in chart["series"]}
        assert len(xs) == 1, name
    assert "data: 2026-11-01" in (tmp_path / "README.md").read_text("utf-8")
