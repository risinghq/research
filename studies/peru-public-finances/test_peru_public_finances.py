import json

from datetime import date
from typing import TYPE_CHECKING

import bcrp
import httpx2
import peru_public_finances as study


if TYPE_CHECKING:
    from pathlib import Path


QUARTERS = [("T3.25", "100"), ("T4.25", "100"), ("T1.26", "100")]
# A spread at the end of 2025, a year before the last day, and on the last day.
DAYS = [("04.Dic.25", "120"), ("31.Dic.25", "130"), ("04.Dic.26", "125")]
ANSWERS = {
    study.RESULT: [("Sep.2026", "-0.9"), ("Oct.2026", "-0.7")],
    study.REVENUE: [("2017", "18"), ("2018", "19"), ("2019", "20"), ("2025", "19")],
    # S/ 40 of S/ 100 of bonds abroad at the end of 2025, S/ 45 a quarter on.
    study.BONDS_ABROAD: [("T3.25", "35"), ("T4.25", "40"), ("T1.26", "45")],
    study.EMBI: DAYS,
    study.YIELD: DAYS,
}


def bcrp_answer(request: httpx2.Request) -> httpx2.Response:
    code = request.url.path.split("/")[-4]
    rows = ANSWERS.get(code, QUARTERS if code.endswith("Q") else ANSWERS[study.REVENUE])
    periods = [{"name": name, "values": [value]} for name, value in rows]
    return httpx2.Response(200, json={"periods": periods})


def imf_answer(request: httpx2.Request) -> httpx2.Response:
    indicator = request.url.path.split("/")[-6]
    years = {"2019": -1.5, "2025": -2.5, "2026": -9.0}
    values = dict.fromkeys([*study.COUNTRIES, "ARG"], years)
    values["COL"] = {"1990": -4.0, **years}
    return httpx2.Response(200, json={"values": {indicator: values}})


def test_a_run_charts_the_fiscal_result_debt_and_bond_holders(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2025-11-01\n---\n", "utf-8")
    client = bcrp.BcrpClient(transport=httpx2.MockTransport(bcrp_answer))
    http = httpx2.Client(transport=httpx2.MockTransport(imf_answer))

    study.run(client, http, tmp_path, date(2026, 12, 4))

    numbers = json.loads((tmp_path / "numbers.json").read_text("utf-8"))

    assert numbers["fiscal_result_12m_pct_gdp"] == {"2026-09": -0.9, "2026-10": -0.7}
    assert numbers["revenue_2017_2019_mean_pct_gdp"] == 19.0
    assert numbers["non_resident_bond_share_pct"] == {"2025-Q4": 40.0, "2026-Q1": 45.0}
    assert numbers["embi_bp"] == {
        "date": "2026-12-04",
        "value": 125,
        "year_to_date_change": -5,
        "year_change": 5,
    }
    assert numbers["imf_debt_pct_gdp"]["Brazil"] == {"2019": -1.5, "2025": -2.5}
    assert "data: 2026-10-01" in (tmp_path / "README.md").read_text("utf-8")
    chart = json.loads((tmp_path / "regional-debt.json").read_text("utf-8"))
    labels = [s["label"] for s in chart["series"]]
    assert labels == ["Peru", "Chile", "Mexico", "Colombia", "Brazil"]
    years = {tuple(p["x"] for p in s["points"]) for s in chart["series"]}
    assert years == {("2019", "2025")}
