import csv
import json

from typing import TYPE_CHECKING

import peru_universities_canon as study


if TYPE_CHECKING:
    from pathlib import Path


def write_csv(path: Path, header: str, rows: list[list[object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header.split(","))
        writer.writerows(rows)


def tables(tmp_path: Path) -> None:
    write_csv(
        tmp_path / "canon.csv",
        "fund,year,pliego,tipo,item,grupo,pia,pim,devengado",
        # Quillabamba spends a tenth of its canon budget, Ica nearly all.
        [
            [
                "canon",
                "2025",
                "556",
                "PROYECTO",
                "2.6.2.2",
                "INFRAESTRUCTURA Y EQUIPAMIENTO",
                100,
                100,
                10,
            ],
            [
                "canon",
                "2025",
                "570",
                "PROYECTO",
                "2.6.2.2",
                "INVESTIGACION APLICADA",
                100,
                100,
                90,
            ],
            [
                "canon",
                "2026",
                "556",
                "PROYECTO",
                "2.6.2.2",
                "INFRAESTRUCTURA Y EQUIPAMIENTO",
                50,
                50,
                5,
            ],
        ],
    )
    write_csv(
        tmp_path / "projects.csv",
        "year,pliego,project,pia,pim,devengado",
        [["2025", "556", "P1", 100, 100, 10]],
    )
    write_csv(
        tmp_path / "project_names.csv", "pliego,project,name", [["556", "P1", "Campus"]]
    )
    write_csv(
        tmp_path / "items.csv",
        "item,name",
        [["2.6.2.2", "EDIFICIOS O UNIDADES NO RESIDENCIALES"]],
    )
    write_csv(
        tmp_path / "universities.csv",
        "pliego,mef_name",
        [
            ["556", "U.N. INTERCULTURAL DE QUILLABAMBA"],
            ["570", "U.N. SAN LUIS GONZAGA DE ICA"],
        ],
    )
    write_csv(
        tmp_path / "revenue.csv",
        "year,pliego,generica,tipo,pia,pim,recaudado",
        [
            ["2012", "556", "9", "", 10, 5, 10],
            ["2025", "556", "4", "N", 50, 50, 50],
            ["2025", "556", "5", "", 0, 0, 20],
            ["2025", "556", "9", "", 100, 10, 100],
            ["2025", "570", "4", "H", 100, 100, 100],
            ["2025", "570", "9", "", 50, 40, 50],
            ["2026", "556", "4", "N", 40, 40, 40],
            ["2026", "556", "9", "", 200, 12, 200],
            ["2026", "570", "9", "", 60, 30, 60],
        ],
    )
    (tmp_path / "source.json").write_text(
        json.dumps({"daily_modified": "2026-11-21", "revenue_modified": "2026-11-21"}),
        "utf-8",
    )
    (tmp_path / "README.md").write_text("---\ndata: 2026-11-20\n---\n", "utf-8")


def test_run_charts_years_of_spending_held(tmp_path: Path) -> None:
    tables(tmp_path)
    numbers = study.run(tmp_path, tmp_path)

    # Quillabamba: balance 200 over 10 spent in 2025 is twenty years; Ica's
    # 60 over 90 is under one. The chart names the longest holder.
    titles = {
        name: json.loads((tmp_path / f"{name}.json").read_text("utf-8"))["title"]
        for name in ("balances", "execution")
    }
    assert titles["balances"] == (
        "Intercultural de Quillabamba holds 20 years of its canon spending"
    )
    assert titles["execution"] == (
        "Public universities spent 50% of their canon budget in 2025, their "
        "highest share since 2012"
    )
    held = numbers["balances_2026"]
    assert isinstance(held, dict)
    assert held["Intercultural de Quillabamba"] == {
        "balance": 200,
        "balance_pim": 12,
        "spent": 10,
        "years_of_spending": 20,
    }
    # The year's balance plus income less spending predicts the next year's.
    check = numbers["balance_check"]
    assert isinstance(check, dict)
    assert check["predicted_2026"] == 220
    assert check["balance_2026"] == 260
    assert "data: 2026-11-21" in (tmp_path / "README.md").read_text("utf-8")
