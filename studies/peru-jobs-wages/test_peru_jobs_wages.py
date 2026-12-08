import io
import json

from typing import TYPE_CHECKING

import bcrp
import httpx2
import openpyxl
import peru_jobs_wages as study


if TYPE_CHECKING:
    from pathlib import Path


def jobs_workbook() -> bytes:
    book = openpyxl.Workbook()
    sheet = book.active
    assert sheet is not None
    sheet.title = "cdro_C7"
    sheet.append(["Cuadro C 7"])
    sheet.append(["PUESTOS DE TRABAJO"])
    sheet.append([])
    sheet.append([None, None, 2025, 2026, None])
    sheet.append([None, "Sectores  2/", "Ago.", "Ago.", "Var. %"])
    sheet.append([])
    sheet.append([None, "Cantidad de puestos de trabajo 3/", 1100, 1200, 9])
    sheet.append([None, "    Agropecuario", 100, 150, 50])
    sheet.append([None, "    Comercio", 200, 150, -25])
    sheet.append([None, "    Otros Servicios   4/", 700, 700, 0])
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


# Monthly values for three months, one year apart where a level matters.
SERIES = {
    "PN31879GM": [("Set.2025", "6300"), ("Set.2026", "6550")],
    "PN31884GM": [("Ago.2026", "2.0"), ("Set.2026", "6.0")],
    "PN01273PM": [("Ago.2026", "4.0"), ("Set.2026", "4.0"), ("Oct.2026", "5.0")],
    "PN38063GM": [("Set.2026", "4.4"), ("Oct.2026", "4.3")],
}


def bcrp_answer(request: httpx2.Request) -> httpx2.Response:
    code = request.url.path.split("/")[-4]
    rows = SERIES.get(code, [("Ene.2016", "2.0"), ("Set.2026", "1.0")])
    periods = [{"name": name, "values": [value]} for name, value in rows]
    return httpx2.Response(200, json={"periods": periods})


def test_a_run_charts_jobs_pay_sectors_and_unemployment(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2026-08-01\n---\n", "utf-8")
    client = bcrp.BcrpClient(transport=httpx2.MockTransport(bcrp_answer))
    http = httpx2.Client(
        transport=httpx2.MockTransport(
            lambda _: httpx2.Response(200, content=jobs_workbook())
        )
    )

    numbers = study.run(client, http, tmp_path)

    assert numbers["formal_jobs_added_thousands"] == 250
    assert numbers["jobs_growth_pct_mean_2016_2019"] == {
        "All formal jobs": 2.0,
        "Private jobs": 2.0,
    }
    assert numbers["pay_growth_pct_quarterly_2026"] == {
        "Average pay": {},
        "Consumer prices": {},
        "Average pay after prices": {},
    }
    assert numbers["pay_growth_pct_2026"] == {
        "Average pay": {"2026-08": 2.0, "2026-09": 6.0},
        "Consumer prices": {"2026-08": 4.0, "2026-09": 4.0},
        "Average pay after prices": {"2026-08": -1.9, "2026-09": 1.9},
    }
    assert numbers["sector_month"] == "2026-08"
    assert numbers["sector_jobs_change_thousands"] == {
        "Farming": 0.1,
        "Trade": -0.1,
        "Services, public jobs included": 0.0,
    }
    assert numbers["sector_share_pct"] == {
        "Farming": 15.0,
        "Trade": 15.0,
        "Services, public jobs included": 70.0,
    }
    charts = {
        name: json.loads((tmp_path / f"{name}.json").read_text("utf-8"))
        for name in ("formal-jobs", "pay", "sectors", "lima-unemployment")
    }
    assert {name: c["title"] for name, c in charts.items()} == {
        "formal-jobs": "Formal jobs in Peru grew 1.0% in the year to September "
        "2026, below the 2.0% average of 2016 to 2019",
        "pay": "Formal pay rose 6.0% in the year to September 2026 and Lima's "
        "prices rose 4.0%, so pay after prices rose 1.9%",
        "sectors": "Farming had 50.0% more payroll jobs in August 2026 than a "
        "year before, the fastest growth of any sector",
        "lima-unemployment": "Lima's unemployment rate fell to 4.30% in the "
        "three months to October 2026, the lowest since at least 2026",
    }
    assert {len(s["points"]) for s in charts["pay"]["series"]} == {2}
    assert "data: 2026-09-01" in (tmp_path / "README.md").read_text("utf-8")
