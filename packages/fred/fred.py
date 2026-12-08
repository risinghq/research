"""Reads series from FRED, the Federal Reserve Bank of St. Louis's database.

FRED's graph CSV needs no key. It republishes each US source the day it is
released, and dates each value as FRED dates it: a day for a daily series and
the first day of the period for a monthly or quarterly one.
"""

import csv
import io
import time

from typing import TYPE_CHECKING


if TYPE_CHECKING:
    import httpx2

CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv"
SOURCE = "FRED, Federal Reserve Bank of St. Louis"
# Seconds between tries of a request a retry can pass; the last try is not
# followed by a pause.
PAUSES = (2, 5, 10, 20, 0)

type Values = list[tuple[str, float]]


def series(http: httpx2.Client, code: str, first: str) -> Values:
    """Series `code` from day `first`, oldest first. FRED writes a day with no
    value, such as a market holiday, as `.` or an empty field, and it is left
    out.

    After a few quick requests FRED answers a valid series with 404 for some
    seconds, so a 404 is retried like a server error."""
    for pause in PAUSES:
        response = http.get(CSV, params={"id": code, "cosd": first})
        if response.status_code < 500 and response.status_code != 404:
            break
        time.sleep(pause)
    response.raise_for_status()
    rows = csv.reader(io.StringIO(response.text))
    next(rows)
    return [(day, float(value)) for day, value in rows if value not in {"", "."}]
