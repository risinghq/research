import json

from datetime import date
from typing import TYPE_CHECKING

import bcrp
import httpx2
import peru_external as study


if TYPE_CHECKING:
    from pathlib import Path


MONTHS = ["Ene", "Feb", "Mar", "Abr", "May", "Jun"]
MONTHS += ["Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
# A surplus of one billion dollars a month, so the year's sum is twelve.
MONTHLY = [(f"{m}.2026", "1000") for m in MONTHS]
QUARTERS = [f"T{q}.26" for q in range(1, 5)]
# Prices a year, eleven months and a month before the last day.
PRICES = [
    ("04.Dic.25", "400"),
    ("31.Dic.25", "500"),
    ("04.Nov.26", "600"),
    ("04.Dic.26", "550"),
]
ANSWERS = {
    # $10m of current account and $50m of exports each quarter; exports are a
    # quarter of GDP, so GDP is $200m a quarter and the balance 5% of it.
    study.CURRENT: [(q, "10") for q in QUARTERS],
    study.EXPORTS: [(q, "50") for q in QUARTERS],
    study.EXPORTS_GDP: [(q, "25") for q in QUARTERS],
    study.COPPER: PRICES,
}


def bcrp_answer(request: httpx2.Request) -> httpx2.Response:
    code = request.url.path.split("/")[-4]
    rows = ANSWERS.get(code, MONTHLY if code.endswith("M") else ANSWERS[study.CURRENT])
    periods = [{"name": name, "values": [value]} for name, value in rows]
    return httpx2.Response(200, json={"periods": periods})


def cftc_answer(request: httpx2.Request) -> httpx2.Response:
    assert study.CFTC_COPPER in request.url.params["$where"]
    rows = [
        {
            "report_date_as_yyyy_mm_dd": f"2026-12-0{day}T00:00:00.000",
            "noncomm_positions_long_all": long,
            "noncomm_positions_short_all": "500",
        }
        for day, long in ((1, "800"), (8, "300"))
    ]
    return httpx2.Response(200, json=rows)


def test_a_run_charts_prices_positions_and_the_external_accounts(
    tmp_path: Path,
) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2025-11-01\n---\n", "utf-8")
    client = bcrp.BcrpClient(transport=httpx2.MockTransport(bcrp_answer))
    http = httpx2.Client(transport=httpx2.MockTransport(cftc_answer))

    study.run(client, http, tmp_path, date(2026, 12, 4))

    numbers = json.loads((tmp_path / "numbers.json").read_text("utf-8"))

    assert numbers["copper"] == {
        "date": "2026-12-04",
        "value": 5.5,
        "month_pct": -8.3,
        "year_to_date_pct": 10.0,
        "year_pct": 37.5,
    }
    assert numbers["copper_peak"] == ["2026-11-04", 6.0]
    assert numbers["copper_net_long_contracts"] == {
        "2026-12-01": 300,
        "2026-12-08": -200,
    }
    assert numbers["current_account_4q_pct_gdp"] == {"2026-Q4": 5.0}
    assert "data: 2026-12-01" in (tmp_path / "README.md").read_text("utf-8")
    charts = {
        name: json.loads((tmp_path / f"{name}.json").read_text("utf-8"))
        for name in (
            "copper",
            "copper-positions",
            "current-account",
            "external-position",
        )
    }
    assert {name: c["title"] for name, c in charts.items()} == {
        "copper": "Copper traded at $5.50 a pound on 4 December 2026, 8.3% below "
        "its peak of $6.00 on 4 November",
        "copper-positions": "Speculators cut their net long copper futures from "
        "300 on 1 December to a net short of 200 on 8 December",
        "current-account": "Peru's current account surplus was 5.00% of GDP in "
        "the four quarters to December 2026",
        "external-position": "Peru's external assets exceeded its liabilities by "
        "10.0% of GDP in December 2026",
    }
    assert charts["copper"]["marks"] == [{"x": "2026-11-04", "label": "2026 peak"}]
    labels = [s["label"] for s in charts["external-position"]["series"]]
    assert labels == ["Assets", "Liabilities", "Net position"]
