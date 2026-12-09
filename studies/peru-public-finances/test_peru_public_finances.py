import json

from datetime import date
from typing import TYPE_CHECKING, Any

import bcrp
import httpx2
import peru_public_finances as study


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
QUARTERS = [("T3.25", "100"), ("T4.25", "100"), ("T1.26", "100")]
DAYS = [("04.Dic.25", "120"), ("31.Dic.25", "130"), ("04.Dic.26", "125")]
REVENUE_FLOW = [(f"{m}.2025", "1000") for m in NAMES] + [
    ("Oct.2026", "2000"),
    ("Nov.2026", "2000"),
]
SPENDING_FLOW = [(f"{m}.2025", "2000") for m in NAMES] + [
    ("Oct.2026", "2500"),
    ("Nov.2026", "2500"),
]
ANSWERS = {
    study.RESULT: [("Sep.2026", "-0.9"), ("Oct.2026", "-0.7")],
    study.REVENUE: [("2024", "18"), ("2025", "19")],
    study.SPENDING: [("2024", "21"), ("2025", "20")],
    study.MONTHLY_REVENUE: REVENUE_FLOW,
    study.MONTHLY_SPENDING: SPENDING_FLOW,
    study.BONDS_ABROAD: [("T3.25", "35"), ("T4.25", "40"), ("T1.26", "45")],
    study.EMBI: DAYS,
    study.YIELD: DAYS,
}
LATEST = {"PER": 30.0, "CHL": 42.0, "MEX": 58.0, "COL": 61.0, "BRA": 92.0}


def bcrp_answer(request: httpx2.Request) -> httpx2.Response:
    code = request.url.path.split("/")[-4]
    rows = ANSWERS.get(code, QUARTERS)
    periods = [{"name": name, "values": [value]} for name, value in rows]
    return httpx2.Response(200, json={"periods": periods})


def imf_answer(request: httpx2.Request) -> httpx2.Response:
    if request.url.path.endswith("fredgraph.csv"):
        rows = "observation_date,DGS10\n2025-12-04,4\n2025-12-31,5\n2026-12-04,6"
        return httpx2.Response(200, text=rows)
    indicator = request.url.path.split("/")[-6]
    values = {
        code: {"2019": 40.0, "2025": value, "2026": 99.0}
        for code, value in LATEST.items()
    }
    values["COL"]["1990"] = 10.0
    values["ARG"] = {"2025": 80.0}
    return httpx2.Response(200, json={"values": {indicator: values}})


def chart(out: Path, name: str) -> dict[str, Any]:
    value: dict[str, Any] = json.loads((out / f"{name}.json").read_text("utf-8"))
    return value


def test_a_run_charts_the_fiscal_result_debt_and_borrowing(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2025-11-01\n---\n", "utf-8")
    client = bcrp.BcrpClient(transport=httpx2.MockTransport(bcrp_answer))
    http = httpx2.Client(transport=httpx2.MockTransport(imf_answer))

    study.run(client, http, tmp_path, date(2026, 12, 4))

    numbers = json.loads((tmp_path / "numbers.json").read_text("utf-8"))
    assert numbers["fiscal_result_12m_pct_gdp"] == {"2026-09": -0.9, "2026-10": -0.7}
    assert numbers["non_resident_bond_share_pct"] == {"2025-Q4": 40.0, "2026-Q1": 45.0}
    assert numbers["embi_bp"] == {
        "date": "2026-12-04",
        "value": 125,
        "year_to_date_change": -5,
        "year_change": 5,
    }
    assert numbers["revenue_12m_sol_bn"]["2026-11"] == 14.0
    assert numbers["spending_12m_sol_bn"]["2026-11"] == 25.0
    assert numbers["imf_debt_pct_gdp"]["Brazil"] == {"2019": 40.0, "2025": 92.0}
    assert "data: 2026-10-01" in (tmp_path / "README.md").read_text("utf-8")

    titles = {
        name: chart(tmp_path, name)["title"]
        for name in (
            "fiscal-result",
            "revenue-spending",
            "regional-debt",
            "borrowing-costs",
        )
    }
    assert titles == {
        "fiscal-result": "Peru's deficit is 0.7% of GDP",
        "revenue-spending": "Revenue has grown 17% in a year, spending 4%",
        "regional-debt": "Peru has the least public debt of five Latin American "
        "countries",
        "borrowing-costs": "Peru borrows at 125.0% in soles and 7.2% in dollars",
    }
    assert chart(tmp_path, "fiscal-result")["references"] == [
        {"label": "2024 cap", "y": -2.8},
        {"label": "2026 cap", "y": -1.8},
    ]
    assert chart(tmp_path, "public-debt")["references"] == [
        {"label": "Ceiling until debt reaches 30%", "y": 38.0},
        {"label": "Goal for 2035", "y": 30.0},
    ]
    bars = chart(tmp_path, "regional-debt")["series"]
    assert [(p["x"], p["y"]) for s in bars for p in s["points"]] == [
        ("Peru", 30.0),
        ("Chile", 42.0),
        ("Mexico", 58.0),
        ("Colombia", 61.0),
        ("Brazil", 92.0),
    ]
    labels = [s["label"] for s in chart(tmp_path, "borrowing-costs")["series"]]
    assert labels == [
        "Ten-year sol bond yield",
        "Ten-year dollar bond yield",
    ]
