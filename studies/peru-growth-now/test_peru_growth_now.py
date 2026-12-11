import json

from typing import TYPE_CHECKING

import bcrp
import httpx2
import peru_growth_now as study
import pytest


if TYPE_CHECKING:
    from pathlib import Path

QUARTERS = ("T1.25", "T2.25", "T3.25", "T1.26", "T2.26", "T3.26")
# Each part in each quarter of 2025, then of 2026. Output is 100, then 103:
# consumption and private investment add 6 to spending and imports take 3.
LEVELS = {
    "PN02529AQ": (60, 62),
    "PN02530AQ": (10, 10),
    "PN02533AQ": (20, 24),
    "PN02534AQ": (5, 5),
    "PN02535AQ": (0, 0),
    "PN02536AQ": (25, 25),
    "PN02537AQ": (20, 23),
    study.GDP: (100, 103),
}
# Spending outgrows output in every quarter but the fourth of 2025.
GROWTH = {
    study.DEMAND_GROWTH: (6.0, 6.0, 6.0, 2.0, 6.0, 6.0, 6.0),
    study.GDP_GROWTH: (3.0, 3.0, 3.0, 3.0, 3.0, 3.0, 3.0),
}
GROWTH_QUARTERS = ("T1.25", "T2.25", "T3.25", "T4.25", "T1.26", "T2.26", "T3.26")


def periods(code: str) -> list[dict[str, object]]:
    if code in GROWTH:
        pairs = zip(GROWTH_QUARTERS, GROWTH[code], strict=True)
        return [{"name": q, "values": [str(v)]} for q, v in pairs]
    before, after = LEVELS[code]
    return [
        {"name": q, "values": [str(after if q.endswith("26") else before)]}
        for q in QUARTERS
    ]


def bcrp_answer(request: httpx2.Request) -> httpx2.Response:
    code = request.url.path.split("/")[-4]
    return httpx2.Response(200, json={"periods": periods(code)})


def test_a_run_splits_growth_into_what_each_part_added(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2026-06-30\n---\n", "utf-8")
    client = bcrp.BcrpClient(transport=httpx2.MockTransport(bcrp_answer))

    result = study.run(client, tmp_path)

    assert result["gdp_growth_ytd_pct"] == 3.0
    added = result["contributions_ytd_pts"]
    assert isinstance(added, dict)
    assert added["Private investment"] == 4.0
    assert added["Imports"] == -3.0
    assert result["contributions_sum_pts"] == 3.0
    # Spending rose by 6, imports supplied 3 of it.
    assert result["imports_share_of_spending_rise_pct"] == 50.0
    assert result["spending_growth_ytd_pct"] == pytest.approx(6 / 95 * 100, abs=0.01)
    assert result["quarters_spending_above_output"] == 3
    bars = json.loads((tmp_path / "contributions.json").read_text("utf-8"))
    assert bars["title"] == "Imports met 50% of the rise in spending"
    assert "January to September 2026 against" in bars["subtitle"]
    assert bars["series"][0]["points"][0] == {"x": "Private investment", "y": 4.0}
    assert "data: 2026-09-30" in (tmp_path / "README.md").read_text("utf-8")
