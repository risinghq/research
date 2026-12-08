import io

import openpyxl
import sunat


def workbook() -> bytes:
    """A cuadro C7 sheet in SUNAT's layout: a title block, years on row 4
    over the first month of each year, month abbreviations on row 5."""
    book = openpyxl.Workbook()
    sheet = book.active
    assert sheet is not None
    sheet.title = "cdro_C7"
    sheet.append(["Cuadro C7"])
    sheet.append([])
    sheet.append([])
    sheet.append([None, None, 2024, None, 2025])
    sheet.append([None, "Sector", "Nov.", "Dic.", "Ene."])
    sheet.append([None, "Cantidad de puestos", 100, 110, 120])
    sheet.append([None, "Pesca", 5, None, 7])
    sheet.append([None, "Agropecuario", 30, 31, 32])
    sheet.append([None, "Pesca y acuicultura", 9, 9, 9])
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


def test_payroll_jobs_reads_requested_rows_in_request_order() -> None:
    rows = {"agropecuario": "Farming", "pesca": "Fishing", "minería": "Mining"}

    jobs = sunat.payroll_jobs(workbook(), rows)

    assert list(jobs) == ["Farming", "Fishing"]
    assert jobs["Farming"] == [("2024-11", 30.0), ("2024-12", 31.0), ("2025-01", 32.0)]
    # The first matching row wins, and an empty cell is skipped.
    assert jobs["Fishing"] == [("2024-11", 5.0), ("2025-01", 7.0)]
