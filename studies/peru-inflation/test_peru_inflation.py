import json

from datetime import date
from typing import TYPE_CHECKING

import bcrp
import httpx2
import peru_inflation as study


if TYPE_CHECKING:
    from pathlib import Path


NAMES = [
    "Ene",
    "Feb",
    "Mar",
    "Abr",
    "May",
    "Jun",
    "Jul",
    "Ago",
    "Sep",
    "Oct",
    "Nov",
    "Dic",
]
# Thirteen months of 1% monthly changes, so two of them close a twelve-month run.
MONTHLY = [(f"{m}.2025", "1.0") for m in NAMES] + [("Ene.2026", "1.0")]
ANSWERS = {
    # The survey ends a month before prices, as BCRP publishes it later.
    study.EXPECTED: MONTHLY[:-1],
    study.RATE: [("31.Dic.25", "4.25"), ("02.Ene.26", "4.50"), ("05.Ene.26", "4.50")],
    bcrp.SOL: [("02.Ene.26", "3.40"), ("05.Ene.26", "3.35"), ("06.Ene.26", "3.45")],
}


def bcrp_answer(request: httpx2.Request) -> httpx2.Response:
    code = request.url.path.split("/")[-4]
    rows = ANSWERS.get(code, MONTHLY)
    periods = [{"name": name, "values": [value]} for name, value in rows]
    return httpx2.Response(200, json={"periods": periods})


def test_a_run_charts_prices_expectations_the_rate_and_the_sol(
    tmp_path: Path,
) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2025-11-01\n---\n", "utf-8")
    client = bcrp.BcrpClient(transport=httpx2.MockTransport(bcrp_answer))

    study.run(client, tmp_path, date(2026, 1, 31))

    numbers = json.loads((tmp_path / "numbers.json").read_text("utf-8"))

    assert numbers["latest_month"] == "2026-01"
    assert numbers["group_inflation_pct"]["Fuels"] == {
        "2025-12": 12.7,
        "2026-01": 12.7,
    }
    assert numbers["policy_rate_pct"] == 4.5
    assert numbers["policy_rate_before_pct"] == 4.25
    assert numbers["policy_rate_changed"] == "2026-01-02"
    assert numbers["real_rate_pct"] == 3.5
    assert numbers["real_rate_month_end_pct"] == {"2025-12": 3.25, "2026-01": 3.5}
    assert numbers["sol_low_this_year"] == ["2026-01-05", 3.35]
    assert numbers["sol_high_this_year"] == ["2026-01-06", 3.45]
    assert "data: 2026-01-01" in (tmp_path / "README.md").read_text("utf-8")
    chart = json.loads((tmp_path / "inflation.json").read_text("utf-8"))
    labels = [s["label"] for s in chart["series"]]
    assert labels == [
        "All prices",
        "Excluding food and energy",
        "Top of the target range",
    ]
