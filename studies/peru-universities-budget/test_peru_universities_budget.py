import json

from typing import TYPE_CHECKING

import peru_universities_budget as study


if TYPE_CHECKING:
    from pathlib import Path

KEY = ("year", "pliego", "rubro", "generica", "tipo")
MONEY = ("pia", "pim", "certificado", "devengado")


def row(
    year: int,
    pliego: str,
    rubro: str,
    generica: str,
    pia: float,
    pim: float,
    devengado: float,
) -> list[str]:
    """`pia`, `pim` and `devengado` in million soles, written as soles."""
    return [
        str(year),
        pliego,
        rubro,
        generica,
        "PROYECTO" if generica == "2.6" else "ACTIVIDAD",
        f"{pia * 1e6:.2f}",
        f"{pim * 1e6:.2f}",
        f"{devengado * 1e6:.2f}",
        f"{devengado * 1e6:.2f}",
    ]


def tables(tmp_path: Path) -> Path:
    rows = [
        # San Marcos: Treasury money rises for 2026, pay takes the rise.
        row(2025, "510", "RECURSOS ORDINARIOS", "2.1", 300, 320, 290),
        row(2025, "510", "RECURSOS ORDINARIOS", "2.6", 50, 55, 30),
        row(2025, "510", "RECURSOS DIRECTAMENTE RECAUDADOS", "2.3", 200, 210, 190),
        row(2026, "510", "RECURSOS ORDINARIOS", "2.1", 330, 340, 200),
        row(2026, "510", "RECURSOS ORDINARIOS", "2.6", 40, 40, 10),
        row(2026, "510", "RECURSOS DIRECTAMENTE RECAUDADOS", "2.3", 190, 190, 60),
        # Another university, cut for 2026.
        row(2025, "518", "RECURSOS ORDINARIOS", "2.1", 100, 100, 90),
        row(2025, "518", "RECURSOS ORDINARIOS", "2.6", 60, 60, 45),
        row(2026, "518", "RECURSOS ORDINARIOS", "2.1", 110, 110, 80),
        row(2026, "518", "RECURSOS ORDINARIOS", "2.6", 20, 20, 5),
    ]
    header = ",".join([*KEY, *MONEY])
    (tmp_path / "budget.csv").write_text(
        header + "\n" + "\n".join(",".join(r) for r in rows) + "\n", "utf-8"
    )
    (tmp_path / "monthly.csv").write_text(
        "year,month,pliego,devengado\n2025,12,510,190000000\n", "utf-8"
    )
    (tmp_path / "universities.csv").write_text(
        "pliego,mef_name\n510,U.N. MAYOR DE SAN MARCOS\n518,U.N. AGRARIA LA MOLINA\n",
        "utf-8",
    )
    (tmp_path / "source.json").write_text(
        json.dumps({"daily_modified": "2026-12-07"}) + "\n", "utf-8"
    )
    (tmp_path / "README.md").write_text("---\ndata: 2026-11-20\n---\n", "utf-8")
    return tmp_path


def test_run_writes_charts_with_finding_titles(tmp_path: Path) -> None:
    study.run(tables(tmp_path), tmp_path)

    titles = {
        name: json.loads((tmp_path / f"{name}.json").read_text("utf-8"))["title"]
        for name in ("ordinary", "changes", "san-marcos", "spent")
    }
    # Treasury PIA fell 510 -> 500, so 2% below the 2025 peak.
    assert titles["ordinary"] == (
        "Treasury money for public universities is 2% below its 2025 peak"
    )
    # Investment PIA fell 110 -> 60, so 45%.
    assert titles["changes"] == (
        "Universities' 2026 opening budgets cut investment 45% while pay still grew"
    )
    assert titles["san-marcos"] == (
        "San Marcos' opening budget still rose for 2026, to S/ 560 million"
    )
    # Investment spent 75 of 115 PIM in 2025, so 35% unspent.
    assert titles["spent"] == (
        "Universities leave 35% of their investment budget unspent"
    )

    numbers = json.loads((tmp_path / "numbers.json").read_text("utf-8"))
    assert numbers["opening_change"] == {
        "Pay": 40000000,
        "Pensions": 0,
        "Goods and services": -10000000,
        "Donations": 0,
        "Other spending": 0,
        "Investment": -50000000,
    }
    assert "data: 2026-12-07" in (tmp_path / "README.md").read_text("utf-8")
