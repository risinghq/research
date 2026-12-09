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
MONTHLY = [(f"{m}.2026", "1000") for m in MONTHS]
QUARTERS = [f"T{q}.26" for q in range(1, 5)]
PRICES = [
    ("04.Dic.25", "400"),
    ("31.Dic.25", "500"),
    ("04.Nov.26", "600"),
    ("04.Dic.26", "550"),
]
INDEXES = {
    study.EXPORT_PRICES: [
        ("Ene.2026", "100"),
        ("Feb.2026", "100"),
        ("Mar.2026", "200"),
        ("Abr.2026", "200"),
    ],
    study.IMPORT_PRICES: [
        ("Ene.2026", "100"),
        ("Feb.2026", "100"),
        ("Mar.2026", "100"),
        ("Abr.2026", "120"),
    ],
    study.TERMS: [
        ("Ene.2026", "100"),
        ("Feb.2026", "100"),
        ("Mar.2026", "200"),
        ("Abr.2026", "166"),
    ],
}
ANSWERS = {
    study.CURRENT: [(q, "10") for q in QUARTERS],
    study.EXPORTS: [(q, "50") for q in QUARTERS],
    study.EXPORTS_GDP: [(q, "25") for q in QUARTERS],
    study.COPPER: PRICES,
    **INDEXES,
}


def bcrp_answer(request: httpx2.Request) -> httpx2.Response:
    code = request.url.path.split("/")[-4]
    rows = ANSWERS.get(code, MONTHLY if code.endswith("M") else ANSWERS[study.CURRENT])
    periods = [{"name": name, "values": [value]} for name, value in rows]
    return httpx2.Response(200, json={"periods": periods})


def test_a_run_charts_prices_and_the_external_accounts(
    tmp_path: Path,
) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2025-11-01\n---\n", "utf-8")
    client = bcrp.BcrpClient(transport=httpx2.MockTransport(bcrp_answer))

    study.run(client, tmp_path, date(2026, 12, 4))

    numbers = json.loads((tmp_path / "numbers.json").read_text("utf-8"))

    assert numbers["copper"] == {
        "date": "2026-12-04",
        "value": 5.5,
        "month_pct": -8.3,
        "year_to_date_pct": 10.0,
        "year_pct": 37.5,
    }
    assert numbers["copper_peak"] == ["2026-11-04", 6.0]
    assert numbers["import_price_index"] == {
        "2026-01": 100.0,
        "2026-02": 100.0,
        "2026-03": 100.0,
        "2026-04": 120.0,
    }
    assert numbers["current_account_4q_pct_gdp"] == {"2026-Q4": 5.0}
    assert "data: 2026-12-01" in (tmp_path / "README.md").read_text("utf-8")
    charts = {
        name: json.loads((tmp_path / f"{name}.json").read_text("utf-8"))
        for name in (
            "copper",
            "trade-prices",
            "current-account",
            "external-position",
        )
    }
    assert {name: c["title"] for name, c in charts.items()} == {
        "copper": "Copper has fallen 8.3% since its November peak",
        "trade-prices": "Import prices have risen 20% since March 2026, "
        "against 0% for export prices",
        "current-account": "Peru's surplus with the rest of the world is 5.0% of GDP",
        "external-position": "Peru owns more abroad than it owes, by 10% of GDP",
    }
    assert charts["copper"]["marks"] == [{"x": "2026-11-04", "label": "2026 peak"}]
    labels = [s["label"] for s in charts["external-position"]["series"]]
    assert labels == ["Net position"]
