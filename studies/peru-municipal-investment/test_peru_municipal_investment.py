import io
import json
import zipfile

from typing import TYPE_CHECKING

import httpx2
import mef
import peru_municipal_investment as study


if TYPE_CHECKING:
    from pathlib import Path


# A daily file's columns, cut to the ones the study reads.
COLUMNS = [
    "ANO_EJE",
    "MES_EJE",
    "NIVEL_GOBIERNO",
    "NIVEL_GOBIERNO_NOMBRE",
    "SEC_EJEC",
    "EJECUTORA_NOMBRE",
    "DEPARTAMENTO_EJECUTORA_NOMBRE",
    "PROVINCIA_EJECUTORA_NOMBRE",
    "DISTRITO_EJECUTORA_NOMBRE",
    "TIPO_ACT_PROY",
    "RUBRO_NOMBRE",
    *(f"MONTO_{stage}" for stage in mef.STAGES),
]
CUTERVO = ("300613", "MUNICIPALIDAD DISTRITAL DE SAN JUAN DE CUTERVO", "CAJAMARCA")
HUARI = ("300151", "MUNICIPALIDAD PROVINCIAL DE HUARI", "ANCASH")
GROUP = ("302001", "MANCOMUNIDAD MUNICIPAL DEL VALLE", "ANCASH")


def line(
    year: int,
    month: int,
    unit: tuple[str, str, str],
    kind: str,
    pim: float = 0,
    spent: float = 0,
    funding: str = "RECURSOS ORDINARIOS",
) -> str:
    code, name, department = unit
    stages = {"PIM": pim, "DEVENGADO": spent}
    values = [
        str(year),
        str(month),
        "M",
        "GOBIERNOS LOCALES",
        code,
        name,
        department,
        "",
        "",
        kind,
        funding,
        *(str(stages.get(stage, 0)) for stage in mef.STAGES),
    ]
    return ",".join(f'"{v}"' for v in values)


def daily_zip(lines: list[str]) -> bytes:
    text = "\n".join([",".join(f'"{c}"' for c in COLUMNS), *lines])
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("gasto.csv", text.encode("utf-8-sig"))
    return buffer.getvalue()


DAILY = {
    2025: daily_zip(
        [
            line(2025, 0, CUTERVO, "2", pim=100),
            line(2025, 11, CUTERVO, "2", spent=60),
            line(2025, 12, CUTERVO, "2", spent=40),
        ]
    ),
    2026: daily_zip(
        [
            line(2026, 0, CUTERVO, "2", pim=100),
            line(2026, 3, CUTERVO, "2", spent=30),
            # An activity, not a project: salaries and upkeep.
            line(2026, 3, CUTERVO, "3", pim=500, spent=400),
            line(
                2026,
                0,
                HUARI,
                "2",
                pim=200,
                funding=(
                    "CANON Y SOBRECANON, REGALIAS, RENTA DE ADUANAS Y PARTICIPACIONES"
                ),
            ),
            line(
                2026,
                11,
                HUARI,
                "2",
                spent=150,
                funding=(
                    "CANON Y SOBRECANON, REGALIAS, RENTA DE ADUANAS Y PARTICIPACIONES"
                ),
            ),
            line(2026, 0, GROUP, "2", pim=50),
        ]
    ),
}


def client() -> mef.MefClient:
    def answer(request: httpx2.Request) -> httpx2.Response:
        year = int(request.url.path.rsplit("/", 1)[-1][:4])
        if request.method == "HEAD":
            return httpx2.Response(
                200, headers={"Last-Modified": "Mon, 07 Dec 2026 06:00:00 GMT"}
            )
        return httpx2.Response(200, content=DAILY[year])

    return mef.MefClient(transport=httpx2.MockTransport(answer))


def test_a_fetch_and_run_count_municipalities_by_project_spending(
    tmp_path: Path,
) -> None:
    (tmp_path / "history.csv").write_text(
        "year,month,pia,pim,devengado\n"
        "2024,0,8,10,0\n"
        "2024,12,0,0,5\n"
        "2025,0,90,100,0\n"
        "2025,12,0,0,100\n",
        encoding="utf-8",
    )
    (tmp_path / "README.md").write_text("---\ndata: 2026-11-30\n---\n", "utf-8")
    mef_client = client()
    study.fetch(mef_client, tmp_path)
    mef_client.close()

    numbers = study.run(tmp_path, tmp_path)

    assert numbers["through_month"] == "2026-11"
    assert numbers["municipalities"] == {
        "2025": {"count": 1, "below_half": 0},
        "2026": {"count": 2, "below_half": 1},
    }
    assert numbers["lowest"] == [
        {
            "unit": "300613",
            "name": "San Juan de Cutervo, Cajamarca",
            "pim": 100,
            "share_through": 30.0,
        },
        {
            "unit": "300151",
            "name": "Huari province, Ancash",
            "pim": 200,
            "share_through": 75.0,
        },
    ]
    years = numbers["local_governments"]
    assert isinstance(years, dict)
    # The mancomunidad's budget counts for local government, not as a
    # municipality.
    assert years["2026"]["pim"] == 350
    assert years["2026"]["share_through"] == 51.4
    assert years["2025"]["december_share"] == 40.0
    assert years["2024"]["share_year"] == 50.0
    assert numbers["navigator_against_daily"] == {"navigator": 100, "daily": 100}
    assert numbers["funding"] == {
        "2025": {"Treasury": {"pim": 100, "share_through": 60.0}},
        "2026": {
            "Canon and royalties": {"pim": 200, "share_through": 75.0},
            "Treasury": {"pim": 150, "share_through": 20.0},
        },
    }
    titles = {
        name: json.loads((tmp_path / f"{name}.json").read_text("utf-8"))["title"]
        for name in ("pace", "execution", "bands", "largest")
    }
    assert titles == {
        # 51.4 against 60.0: the open year runs behind.
        "pace": "Local governments' 2026 spending runs behind 2025's",
        "execution": "Local governments have spent less of their budget by "
        "November than in 2025",
        "bands": "1 municipalities have spent less than half their budget, more "
        "than in 2025",
        "largest": "Huari province, Ancash, has spent the most of the 2 largest "
        "municipal budgets",
    }
    assert "data: 2026-12-07" in (tmp_path / "README.md").read_text("utf-8")


def test_execution_title_names_the_year_the_open_year_matches() -> None:
    def budget(pim: float, november: float) -> study.Budget:
        b = study.Budget()
        b.pim = pim
        b.spent = [0.0] * 10 + [november, 0.0]
        return b

    years = {
        "2024": budget(10, 5),
        "2025": budget(100, 59.4),
        "2026": budget(100, 59.39),
    }
    assert study.execution_title(years, 11) == (
        "Local governments' November spending matches 2025's, the highest "
        "since at least 2024"
    )
