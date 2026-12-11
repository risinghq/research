"""Client for the BCRP statistics API at `estadisticas.bcrp.gob.pe`.

The API needs no key and answers a whole daily series from 1996 in one request.
Each period is named `DD.Mon.YY` with a Spanish month abbreviation (`Set` is
September), and a day without a value reads `n.d.`.
"""

import io
import math
import re

from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING, Any

import httpx2
import openpyxl


if TYPE_CHECKING:
    from collections.abc import Mapping

BASE_URL = "https://estadisticas.bcrp.gob.pe/estadisticas/series/api/"
# BCRP's firewall answers 403 to httpx2's default user agent (2026-11-21).
USER_AGENT = "risinghq-research (+https://github.com/risinghq/research)"
SOL = "PD04638PD"
COPPER = "PD04701XD"
# The daily series the studies read, by BCRP code.
SERIES = {
    SOL: "interbank exchange rate, soles per US dollar, sell",
    COPPER: "copper, London, US cents per pound",
}
_MONTHS = {
    "Ene": 1,
    "Feb": 2,
    "Mar": 3,
    "Abr": 4,
    "May": 5,
    "Jun": 6,
    "Jul": 7,
    "Ago": 8,
    "Set": 9,
    # Monthly series name September `Sep`; daily ones use `Set`.
    "Sep": 9,
    "Oct": 10,
    "Nov": 11,
    "Dic": 12,
}


# The survey workbook names months in full and spells September `setiembre`.
_SURVEY_MONTHS = {
    "enero": 1,
    "febrero": 2,
    "marzo": 3,
    "abril": 4,
    "mayo": 5,
    "junio": 6,
    "julio": 7,
    "agosto": 8,
    "setiembre": 9,
    "octubre": 10,
    "noviembre": 11,
    "diciembre": 12,
    # A typo the workbook carries for December 2015 (2026-12-11).
    "dicembre": 12,
}
_SURVEY_DAY = re.compile(r"\d+ de (\w+)(?: del?)?\s*(\d{4})?")
_TARGET = re.compile(r"Expectativas anuales del? (\d{4})")


@dataclass(frozen=True)
class GrowthExpectation:
    """The median growth forecast for `target` that each group gave in the
    survey of `month` (`YYYY-MM`), in percent, or None where BCRP has none."""

    month: str
    target: int
    analysts: float | None
    financial: float | None
    firms: float | None


def period_day(name: str) -> date:
    """`02.Ene.97` as 1997-01-02. Series start in the 1990s, so `9x` is 199x."""
    day, month, year = name.split(".")
    two = int(year)
    return date(1900 + two if two >= 90 else 2000 + two, _MONTHS[month], int(day))


def period_name(name: str) -> str:
    """A monthly `Oct.2026` as `2026-10`, a quarterly `T3.26` as `2026-Q3`, an
    annual `2025` as itself. Quarterly years have two digits, and series start
    in the 1980s."""
    if name.isdigit():
        return name
    if name.startswith("T") and name[1:2].isdigit():
        quarter, year = name[1:].split(".")
        century = "19" if int(year) >= 80 else "20"
        return f"{century}{year}-Q{quarter}"
    month, year = name.split(".")
    return f"{year}-{_MONTHS[month]:02}"


def number(value: str) -> float | None:
    """A published value, or None for `n.d.` and for a corrupt cell: the
    policy rate's 14.Set.17 reads `3.7512301,2011-04-07,3.75` (2026-12-07)."""
    try:
        result = float(value)
    except ValueError:
        return None
    return result if math.isfinite(result) else None


def parse_periods(body: Mapping[str, Any]) -> list[tuple[str, float]]:
    """The named values of a one-series monthly or quarterly answer, without
    the periods that have no number."""
    return [
        (period_name(p["name"]), y)
        for p in body["periods"]
        if (y := number(p["values"][0])) is not None
    ]


def parse_series(body: Mapping[str, Any]) -> list[tuple[date, float]]:
    """The dated values of a one-series answer, without the days that have no
    number."""
    return [
        (period_day(p["name"]), y)
        for p in body["periods"]
        if (y := number(p["values"][0])) is not None
    ]


def _percent(cell: object) -> float | None:
    if isinstance(cell, int | float) and math.isfinite(cell):
        return round(100 * cell, 4)
    return None


def _survey_month(label: str, previous: tuple[int, int] | None) -> tuple[int, int]:
    """The (year, month) of a survey row, given the row above. Two slips in
    the workbook (2026-12-11): `30 de setiembre` in the 2021 block has no
    year, so it takes the year above; and the 2012 block ends on `31 de enero
    del 2012` right after December 2012, for January 2013. Rows are not
    strictly in order (March 2011 comes before February 2011), so only a
    date more than six months behind the row above is read as a year slip."""
    day = _SURVEY_DAY.match(label.lower())
    if day is None or day[1] not in _SURVEY_MONTHS:
        message = f"not a survey day: {label!r}"
        raise ValueError(message)
    month = _SURVEY_MONTHS[day[1]]
    if day[2]:
        year = int(day[2])
    elif previous is not None:
        year = previous[0]
    else:
        message = f"a survey day without a year opens its block: {label!r}"
        raise ValueError(message)
    if previous is not None and (previous[0] - year) * 12 + previous[1] - month > 6:
        year += 1
    return year, month


def gdp_expectations(content: bytes) -> list[GrowthExpectation]:
    """The growth forecasts of BCRP's macroeconomic expectations survey, from
    its workbook `expectativas-pbi.xlsx`. The `PBI` sheet has a block per
    target year, headed `Expectativas anuales de YYYY` or `del YYYY`, then a
    row per survey with its closing day as Spanish text and the medians of
    analysts, the financial system and non-financial firms as fractions.
    Early on BCRP ran some surveys twice a month; the later one of a month
    stands for it."""
    book = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    found: dict[tuple[int, int, int], GrowthExpectation] = {}
    target: int | None = None
    previous: tuple[int, int] | None = None
    for row in book["PBI"].iter_rows(values_only=True):
        label = str(row[0] or "").strip()
        if heading := _TARGET.match(label):
            target, previous = int(heading[1]), None
            continue
        values = [_percent(cell) for cell in row[1:4]]
        if target is None or not _SURVEY_DAY.match(label.lower()):
            continue
        previous = _survey_month(label, previous)
        if any(v is not None for v in values):
            year, month = previous
            found[target, year, month] = GrowthExpectation(
                f"{year}-{month:02}", target, *values
            )
    return sorted(found.values(), key=lambda e: (e.target, e.month))


class BcrpClient:
    def __init__(self, *, transport: httpx2.BaseTransport | None = None) -> None:
        self._http = httpx2.Client(
            base_url=BASE_URL,
            timeout=120,
            transport=transport,
            headers={"User-Agent": USER_AGENT},
        )

    def close(self) -> None:
        self._http.close()

    def series(self, code: str, start: date, end: date) -> list[tuple[date, float]]:
        response = self._http.get(f"{code}/json/{start.isoformat()}/{end.isoformat()}")
        response.raise_for_status()
        return parse_series(response.json())

    def periods(self, code: str, start: str, end: str) -> list[tuple[str, float]]:
        """A monthly, quarterly or annual series. BCRP takes `start` and `end`
        as `YYYY-M` for a month, `YYYY-Q` for a quarter and `YYYY` for a
        year."""
        response = self._http.get(f"{code}/json/{start}/{end}")
        response.raise_for_status()
        return parse_periods(response.json())
