import json

from typing import TYPE_CHECKING

import bcrp
import httpx2
import peru_private_investment as study


if TYPE_CHECKING:
    from pathlib import Path


QUARTERS = [
    ("T4.24", "5"),
    ("T4.25", "12"),
    ("T1.26", "11"),
    ("T2.26", "17.8"),
    ("T3.26", "13.6"),
]
SHARE = [
    ("T4.12", "20"),
    ("T1.13", "20.5"),
    ("T2.13", "21"),
    ("T3.13", "20.5"),
    ("T3.25", "17"),
    ("T4.25", "15"),
    ("T1.26", "15.5"),
    ("T2.26", "16"),
    ("T3.26", "16.95"),
]
MONTHS = [("Jul.2026", "55"), ("Oct.2026", "50")]
ANSWERS = {
    study.PRIVATE_SHARE: SHARE,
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
    # Twelve-month plans above three-month ones, so firms plan later.
    "PD41405AM": [("Oct.2026", "67")],
    "PD41413AM": [("Oct.2026", "59")],
    "PD41421AM": [("Oct.2026", "69")],
    "PD41429AM": [("Oct.2026", "66")],
    "PD41437AM": [("Oct.2026", "67")],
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
    assert numbers["expectations_12m_latest"]["Services"] == ["2026-10", 67.0]
    assert numbers["share_of_gdp_pct_4q_mean_recent_peak"] == ["2025-Q3", 19.75]
    assert numbers["share_quarterly_pct"] == {"2025-Q3": 17.0, "2026-Q3": 16.95}
    assert numbers["nominal_growth_pct"]["gdp"] == {"2026-Q3": 172.0}
    assert numbers["real_growth_pct"]["exports"] == {"2026-Q3": 172.0}
    titles = {
        name: json.loads((tmp_path / f"{name}.json").read_text("utf-8"))["title"]
        for name in ("growth", "share", "expectations", "confidence")
    }
    assert titles == {
        "growth": "Private investment has grown 10% or more for 4 quarters in a row",
        "share": "Private investment is 15.9% of Peru's economy, "
        "still under its 2025 share",
        "expectations": "Firms in every sector plan to invest more next year than next quarter",
        "confidence": "Firms have grown less hopeful about Peru's economy since "
        "July 2026",
    }
    plans = json.loads((tmp_path / "expectations.json").read_text("utf-8"))
    assert plans["kind"] == "bars"
    assert plans["compare"]["label"] == "Next twelve months"
    assert "data: 2026-10-31" in (tmp_path / "README.md").read_text("utf-8")
