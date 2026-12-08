import json

from typing import TYPE_CHECKING

import bcrp
import httpx2
import peru_private_investment as study


if TYPE_CHECKING:
    from pathlib import Path


QUARTERS = [("T4.25", "12"), ("T1.26", "11"), ("T2.26", "17.8"), ("T3.26", "13.6")]
MONTHS = [("Jul.2026", "55"), ("Oct.2026", "50")]
ANSWERS = {
    # The economy at three months: as high in 2017 as at July 2026's peak.
    "PD38045AM": [
        ("Nov.2017", "63"),
        ("Dic.2017", "50"),
        ("Jul.2026", "62"),
        ("Oct.2026", "49.5"),
    ],
    # The twelve-month series lacks Nov.2017 and adds Ago.2026, which the
    # three-month one lacks.
    "PD37981AM": [
        ("Dic.2017", "60"),
        ("Jul.2026", "72"),
        ("Ago.2026", "70"),
        ("Oct.2026", "63"),
    ],
}


def bcrp_answer(request: httpx2.Request) -> httpx2.Response:
    code = request.url.path.split("/")[-4]
    rows = ANSWERS.get(code, QUARTERS if code.endswith("Q") else MONTHS)
    periods = [{"name": name, "values": [value]} for name, value in rows]
    return httpx2.Response(200, json={"periods": periods})


def test_a_run_charts_confidence_on_the_months_both_series_have(
    tmp_path: Path,
) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2026-09-30\n---\n", "utf-8")
    client = bcrp.BcrpClient(transport=httpx2.MockTransport(bcrp_answer))

    study.run(client, tmp_path)

    numbers = json.loads((tmp_path / "numbers.json").read_text("utf-8"))
    chart = json.loads((tmp_path / "confidence.json").read_text("utf-8"))
    months = {tuple(p["x"] for p in s["points"]) for s in chart["series"]}
    assert months == {("2017-12", "2026-07", "2026-10")}
    assert numbers["confidence"] == {
        "Next three months": {
            "months": {"2026-07": 62.0, "2026-10": 49.5},
            "peak": "2026-07",
            "peak_last_as_high": "2017-11",
        },
        "Next twelve months": {
            "months": {"2026-07": 72.0, "2026-08": 70.0, "2026-10": 63.0},
            "peak": "2026-07",
            "peak_last_as_high": None,
        },
    }
    assert numbers["expectations_12m_latest"]["Services"] == ["2026-10", 50.0]
    titles = {
        name: json.loads((tmp_path / f"{name}.json").read_text("utf-8"))["title"]
        for name in ("growth", "share", "expectations", "confidence")
    }
    assert titles == {
        "growth": "Peru's private investment grew 13.6% on a year before in the "
        "third quarter of 2026, its fourth quarter in a row at 10% or more",
        "share": "Private investment was 13.6% of Peru's GDP in the four "
        "quarters to September 2026, the highest since at least 2026",
        "expectations": "Mining and hydrocarbons firms had the weakest plans to "
        "invest in October 2026, at 50.0, above the 50 that splits more from "
        "less",
        "confidence": "Firms' outlook for Peru's economy peaked in July 2026, "
        "the highest since November 2017, and fell to 49.5 by October 2026",
    }
    assert "data: 2026-10-31" in (tmp_path / "README.md").read_text("utf-8")
