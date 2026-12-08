import json

from datetime import date
from typing import TYPE_CHECKING, Any

import bcrp
import fred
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
    study.RATE: [
        ("30.Dic.25", "4.00"),
        ("31.Dic.25", "4.25"),
        ("02.Ene.26", "4.50"),
        ("05.Ene.26", "4.50"),
    ],
    bcrp.SOL: [("02.Ene.26", "3.40"), ("05.Ene.26", "3.35"), ("06.Ene.26", "3.45")],
}
# The last trading day of 2025, a holiday that FRED writes as ".", and two
# later days.
OIL = {
    study.BRENT: [
        ("2025-12-31", "60"),
        ("2026-01-02", "."),
        ("2026-01-05", "90"),
        ("2026-01-06", "80"),
    ],
    study.DIESEL: [
        ("2025-12-31", "2"),
        ("2026-01-02", "."),
        ("2026-01-05", "3"),
        ("2026-01-06", "2.5"),
    ],
}


def bcrp_answer(request: httpx2.Request) -> httpx2.Response:
    code = request.url.path.split("/")[-4]
    rows = ANSWERS.get(code, MONTHLY)
    periods = [{"name": name, "values": [value]} for name, value in rows]
    return httpx2.Response(200, json={"periods": periods})


def fred_answer(request: httpx2.Request) -> httpx2.Response:
    assert str(request.url).startswith(fred.CSV)
    code = request.url.params["id"]
    lines = [f"observation_date,{code}", *(f"{d},{v}" for d, v in OIL[code])]
    return httpx2.Response(200, text="\n".join(lines))


def chart(out: Path, name: str) -> dict[str, Any]:
    value: dict[str, Any] = json.loads((out / f"{name}.json").read_text("utf-8"))
    return value


def test_a_run_charts_prices_expectations_the_rate_the_sol_and_oil(
    tmp_path: Path,
) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2025-11-01\n---\n", "utf-8")
    client = bcrp.BcrpClient(transport=httpx2.MockTransport(bcrp_answer))
    http = httpx2.Client(transport=httpx2.MockTransport(fred_answer))

    numbers = study.run(client, http, tmp_path, date(2026, 1, 31))

    assert numbers["latest_month"] == "2026-01"
    assert numbers["group_inflation_pct"] == {
        "Food and beverages": {"2025-12": 1.0, "2026-01": 1.0},
        "Fuels": {"2025-12": 12.7, "2026-01": 12.7},
        "Transport fares": {"2025-12": 12.7, "2026-01": 12.7},
        "Excluding food and energy": {"2025-12": 1.0, "2026-01": 1.0},
    }
    assert numbers["policy_rate_pct"] == 4.5
    assert numbers["policy_rate_before_pct"] == 4.25
    assert numbers["policy_rate_changed"] == "2026-01-02"
    assert numbers["real_rate_month_end_pct"] == {"2025-12": 3.25, "2026-01": 3.5}
    assert numbers["sol_low_this_year"] == ("2026-01-05", 3.35)
    assert numbers["sol_high_this_year"] == ("2026-01-06", 3.45)
    assert "data: 2026-01-01" in (tmp_path / "README.md").read_text("utf-8")
    names = ["inflation", "price-groups", "expectations", "policy-rate", "sol", "oil"]
    titles = {name: chart(tmp_path, name)["title"] for name in names}
    assert titles == {
        "inflation": "Lima's inflation was 1.00% in January 2026, the most since "
        "December 2025",
        "price-groups": "Fuels cost 12.7% more in January 2026 than a year "
        "before, and transport fares 12.7% more",
        "expectations": "Firms expected 1.00% inflation in December 2025",
        "policy-rate": "BCRP raised its rate to 4.50% on 2 January 2026, its "
        "first rise since December 2025",
        "sol": "The sol moved between 3.350 and 3.450 per dollar in 2026",
        "oil": "Brent crude peaked at $90 a barrel on 5 January, up from $60 at "
        "the end of 2025",
    }
    for name in ("inflation", "expectations"):
        assert chart(tmp_path, name)["zones"] == [
            {"from": 1.0, "to": 3.0, "label": "BCRP target range"}
        ]
    oil = chart(tmp_path, "oil")["series"]
    assert [[p["y"] for p in s["points"]] for s in oil] == [
        [60.0, 90.0, 80.0],
        [84.0, 126.0, 105.0],
    ]
