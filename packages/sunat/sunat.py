"""Reads SUNAT's tax statistics workbooks.

SUNAT's Nota Tributaria publishes one workbook per table. Cuadro C7 holds the
payroll jobs employers declare in the Planilla Electrónica, by month and by
sector under CIIU revision 3. SUNAT publishes a month a few months after it
ends and revises recent months.
"""

import io

from typing import TYPE_CHECKING

import openpyxl


if TYPE_CHECKING:
    from collections.abc import Mapping

    import httpx2

PAYROLL_JOBS = (
    "https://www.sunat.gob.pe/estadisticasestudios/nota_tributaria/cdro_C7.xlsx"
)
PAYROLL_SOURCE = "SUNAT, Planilla Electrónica, cuadro C7"
_MONTHS = {
    "ene": 1,
    "feb": 2,
    "mar": 3,
    "abr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "ago": 8,
    "set": 9,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dic": 12,
}

type Values = list[tuple[str, float]]


def fetch_payroll_jobs(http: httpx2.Client) -> bytes:
    answer = http.get(PAYROLL_JOBS)
    answer.raise_for_status()
    return answer.content


def payroll_jobs(content: bytes, rows: Mapping[str, str]) -> dict[str, Values]:
    """Jobs by month ("YYYY-MM") for each row whose label in column B starts
    with a key of `rows`, named by its value and in the order of `rows`. The
    first row a key matches wins. Years run along row 4, months along row 5."""
    sheet = openpyxl.load_workbook(io.BytesIO(content), data_only=True)["cdro_C7"]
    table = list(sheet.iter_rows(values_only=True))

    columns: list[tuple[int, str]] = []
    year = None
    for i, (top, month) in enumerate(zip(table[3], table[4], strict=True)):
        if isinstance(top, int):
            year = top
        key = str(month or "").strip().rstrip(".").lower()
        if year is not None and key in _MONTHS:
            columns.append((i, f"{year}-{_MONTHS[key]:02}"))

    found: dict[str, Values] = {}
    for row in table:
        label = str(row[1] or "").strip().lower()
        for prefix, name in rows.items():
            if label.startswith(prefix) and name not in found:
                found[name] = [
                    (x, float(cell))
                    for i, x in columns
                    if isinstance(cell := row[i], int | float)
                ]
    return {name: found[name] for name in rows.values() if name in found}
