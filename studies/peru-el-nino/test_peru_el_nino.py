import io
import json

from typing import TYPE_CHECKING

import bcrp
import httpx2
import openpyxl
import peru_el_nino as study


if TYPE_CHECKING:
    from pathlib import Path


# NOAA's layout: the anomaly follows the temperature with no space when it is
# negative.
WEEKLY = """\
 Weekly SST data starts week centered on 2Sept1981

                Nino1+2      Nino3        Nino34        Nino4
 Week          SST SSTA     SST SSTA     SST SSTA     SST SSTA
 29JUN1983     27.0 4.5     27.9 2.0     27.6-0.3     28.9 0.1
 06JUL1983     26.5 4.0     27.5 1.5     27.4-0.5     28.8 0.0
 02DEC2026     28.7 6.4     30.0 4.9     30.2 3.5     29.9 1.4
"""


def jobs_workbook() -> bytes:
    book = openpyxl.Workbook()
    sheet = book.active
    assert sheet is not None
    sheet.title = "cdro_C7"
    sheet.append(["Cuadro C 7"])
    sheet.append(["PUESTOS DE TRABAJO"])
    sheet.append([])
    sheet.append([None, None, 2023, None, 2024, None, None])
    sheet.append([None, "Sectores  2/", "Nov.", "Dic.", "Nov.", "Dic.", "Var. %"])
    sheet.append([])
    sheet.append([None, "I.", None])
    sheet.append([None, "Cantidad de puestos de trabajo 3/", 900, 910, 950, 960, 5])
    sheet.append([None, "    Agropecuario", 500000, 480000, 430000, 470000, -2])
    sheet.append([None, "    Pesca", 20, 21, 22, 23, 9])
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


def bcrp_answer(request: httpx2.Request) -> httpx2.Response:
    code = request.url.path.split("/")[-4]
    values = {"PN01716AM": "-72.9", "PN09822PM": "7.37"}.get(code, "1.0")
    periods = [
        {"name": "Nov.2024", "values": [values]},
        {"name": "Dic.2024", "values": ["n.d."]},
    ]
    return httpx2.Response(200, json={"periods": periods})


def web_answer(request: httpx2.Request) -> httpx2.Response:
    if request.url.host == "www.cpc.ncep.noaa.gov":
        return httpx2.Response(200, text=WEEKLY)
    return httpx2.Response(200, content=jobs_workbook())


def test_a_run_charts_the_sea_the_economy_and_farm_jobs(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2026-11-25\n---\n", "utf-8")
    client = bcrp.BcrpClient(transport=httpx2.MockTransport(bcrp_answer))
    http = httpx2.Client(transport=httpx2.MockTransport(web_answer))

    numbers = study.run(client, http, tmp_path)

    assert numbers["latest_week"] == "2026-12-02"
    assert numbers["latest_anomaly_c"] == {
        "Niño 1+2, off Peru's coast": 6.4,
        "Niño 3.4, central Pacific": 3.5,
    }
    assert numbers["record_before_2026"] == {
        "Niño 1+2, off Peru's coast": ("1983-06-29", 4.5),
        "Niño 3.4, central Pacific": ("1983-06-29", -0.3),
    }
    assert numbers["coast_weeks_of_2026_above_1983_peak"] == 1
    assert numbers["farm_jobs_change"] == {"2024-11": -70000, "2024-12": -10000}
    assert numbers["farm_jobs_latest"] == ("2024-12", 470000)
    assert numbers["primary_growth_pct_2026"] == {
        "Farming": {},
        "Fishing": {},
        "Mining and hydrocarbons": {},
        "Processing of primary resources": {},
    }
    charts = {
        name: json.loads((tmp_path / f"{name}.json").read_text("utf-8"))
        for name in ("sea", "gdp", "primary", "farm-jobs", "prices")
    }
    assert {name: c["title"] for name, c in charts.items()} == {
        "sea": "The sea off Peru's coast was 6.4°C warmer than usual in the week "
        "of 2 December 2026, above the 4.5°C peak of June 1983",
        "gdp": "Peru's primary sectors grew 1.0% in the year to November 2024, "
        "and the rest of the economy grew 1.0%",
        "primary": "Fishing output fell 72.9% in the year to November 2024",
        "farm-jobs": "Farms declared 10,000 fewer jobs in December 2024 than a "
        "year before, after 70,000 fewer in November 2024",
        "prices": "Food and drink prices in Lima rose 7.37% in the year to "
        "November 2024, against 1.00% for all items",
    }
    sea = charts["sea"]
    assert sea["marks"] == [{"x": "1983-06-29", "label": "1982-83, +4.5°C"}]
    assert "data: 2026-12-02" in (tmp_path / "README.md").read_text("utf-8")
