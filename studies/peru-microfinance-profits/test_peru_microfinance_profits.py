import peru_microfinance_profits as study


def row(
    system: str, year: int, name: str, profit: float, roe: float, arrears: float
) -> dict[str, str]:
    return {
        "system": system,
        "year": str(year),
        "name": name,
        "net_profit": str(profit),
        "roe": str(roe),
        "arrears": str(arrears),
    }


ROWS = [
    # Municipal savings banks: profit nearly doubles, so does its title.
    row("cajas_municipales", 2025, "Total", 100, 10, 6),
    row("cajas_municipales", 2026, "Total", 195, 20, 5),
    row("cajas_municipales", 2025, "CMAC Arequipa", 50, 10, 6),
    row("cajas_municipales", 2026, "CMAC Arequipa", 90, 20, 4),
    row("cajas_municipales", 2025, "CMCP Lima", 50, 10, 6),
    row("cajas_municipales", 2026, "CMCP Lima", 105, 10, 7),
    # The three other systems exist so the profits chart has its peers.
    row("cajas_rurales", 2025, "Total", 5, 1, 7),
    row("cajas_rurales", 2026, "Total", 10, 4, 6),
    row("financieras", 2025, "Total", 120, 14, 5),
    row("financieras", 2026, "Total", 100, 15, 4),
    row("empresas_de_credito", 2025, "Total", 60, 14, 5),
    row("empresas_de_credito", 2026, "Total", 90, 19, 4),
]


def test_titles_and_labels_come_from_the_table() -> None:
    table = study.Table(ROWS)
    firms = study.compared(table)
    cajas = {n: f for n, f in firms.items() if f["system"] == "cajas_municipales"}

    assert (
        study.profits_title(table)
        == "Peru's municipal savings banks nearly doubled their profits in a year"
    )
    assert (
        study.roe_title(cajas) == "Returns rose at 1 of the 2 municipal savings banks"
    )
    assert (
        study.arrears_title(cajas)
        == "Overdue loans fell at 1 of the 2 municipal savings banks"
    )
    assert study.firm_label("CMAC Arequipa") == "Arequipa"
    assert study.firm_label("CMCP Lima") == "Lima"

    profits = study.profits_chart(table)
    series = profits["series"]
    marks = profits["marks"]
    assert isinstance(series, list) and isinstance(marks, list)
    assert [s["label"] for s in series] == [
        "Cajas municipales",
        "Cajas rurales",
        "Empresas financieras",
        "Empresas de crédito",
    ]
    assert [s.get("context") for s in series] == [None, True, True, True]
    assert marks[0]["x"] == str(study.LAST)
