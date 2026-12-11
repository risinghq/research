"""Peru against Chile, Colombia and Mexico, its partners in the Pacific
Alliance: output per person, its growth by period, export prices and
investment, from the World Bank's World Development Indicators.

Output per person is GDP over population at constant 2015 dollars, so a
country's value moves with real growth only, and one country's value over
another's says how far apart they are at 2015 prices and exchange rates.
"""

import argparse
import itertools
import json
import sys

from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING

import figures
import httpx2
import replication
import worldbank


if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

OUT = Path(__file__).parent
COUNTRIES = {"PER": "Peru", "CHL": "Chile", "COL": "Colombia", "MEX": "Mexico"}
HOME = "PER"
LEADER = "CHL"
PER_PERSON = "NY.GDP.PCAP.KD"
GDP = "NY.GDP.MKTP.KD"
POPULATION = "SP.POP.TOTL"
# Gross fixed capital formation, percent of GDP.
INVESTMENT = "NE.GDI.FTOT.ZS"
# Net barter terms of trade: export prices over import prices, 2015 = 100.
PRICES = "TT.PRI.MRCH.XD.WD"
FIRST = 1990
LAST = 2035
# 2002 to 2013 are Peru's fastest years in the data; 2019 is the last year
# before the pandemic.
BREAKS = (1990, 2002, 2013, 2019)
# The share of Chile's output per person the close asks about, and by when.
TARGET = (60.0, 2035)

type Values = list[tuple[int, float]]


def pace(values: Values, first: int, last: int) -> float:
    """Average yearly growth from `first` to `last`, percent."""
    by_year = dict(values)
    ratio = by_year[last] / by_year[first]
    return (float(ratio ** (1 / (last - first))) - 1) * 100


def last_common(by_country: Mapping[str, Values]) -> int:
    """The last year every country has a value for."""
    return min(values[-1][0] for values in by_country.values())


def periods(last: int) -> list[tuple[int, int]]:
    ends = [*BREAKS, last]
    return list(itertools.pairwise(ends))


def relative(by_country: Mapping[str, Values]) -> dict[str, Values]:
    """Each country's value as a percent of the leader's, by year."""
    leader = dict(by_country[LEADER])
    return {
        country: [(y, v / leader[y] * 100) for y, v in values if y in leader]
        for country, values in by_country.items()
        if country != LEADER
    }


def paces(by_country: Mapping[str, Values], last: int) -> dict[str, dict[str, float]]:
    """Average yearly growth by country and period, percent."""
    return {
        country: {f"{a}-{b}": pace(values, a, b) for a, b in periods(last)}
        for country, values in by_country.items()
    }


def peak(values: Values, since: int = FIRST) -> tuple[int, float]:
    """The year with the highest value from `since` on, and the value."""
    return max(((y, v) for y, v in values if y >= since), key=lambda t: t[1])


def recovery_peak(shares: Mapping[str, Values]) -> tuple[int, float]:
    """Peru's highest share of Chile's output per person since the boom began."""
    return peak(shares[HOME], since=BREAKS[1])


def edge_needed(share: float, last: int) -> float:
    """About how many points a year faster than the leader output per person
    must grow to reach the target share of the leader's by the target year."""
    goal, year = TARGET
    return (float((goal / share) ** (1 / (year - last))) - 1) * 100


def series(by_country: Mapping[str, Values]) -> list[dict[str, object]]:
    return [
        {
            "label": COUNTRIES[country],
            "points": [{"x": str(y), "y": figures.y_value(v)} for y, v in values],
        }
        for country, values in by_country.items()
    ]


def catch_up_chart(shares: Mapping[str, Values]) -> dict[str, object]:
    top_year, top = recovery_peak(shares)
    return figures.chart(
        "line",
        figures.Style(
            f"Peru climbed back to {top:.0f}% of Chile's output per person by "
            f"{top_year}, then slipped",
            "Output (GDP) per person as a percent of Chile's, at constant 2015 dollars",
            worldbank.SOURCE,
            "%",
            0,
        ),
        figures.Axis("year"),
        series(shares),
        references={"Chile": 100.0},
    )


def faster_than_home(rates: Mapping[str, Mapping[str, float]], key: str) -> list[str]:
    return [
        COUNTRIES[c]
        for c, by_period in rates.items()
        if by_period[key] > rates[HOME][key]
    ]


def listed(names: Sequence[str]) -> str:
    """Names as "A", "A and B" or "A, B and C"."""
    return " and ".join([", ".join(names[:-1]), names[-1]] if names[1:] else names)


def pace_chart(rates: Mapping[str, Mapping[str, float]]) -> dict[str, object]:
    keys = list(rates[HOME])
    boom, latest = keys[1], keys[-1]
    ahead = faster_than_home(rates, latest)
    since = latest.split("-")[0]
    title = (
        f"Peru grew fastest from {boom.replace('-', ' to ')}, and slower than "
        f"{listed(ahead)} since {since}"
        if ahead and not faster_than_home(rates, boom)
        else f"How fast output per person grew, {keys[0][:4]} to {latest[5:]}"
    )
    return figures.chart(
        "columns",
        figures.Style(
            title,
            "Average yearly growth of output (GDP) per person, percent, at "
            "constant 2015 dollars, by period",
            worldbank.SOURCE,
            "%",
            1,
        ),
        figures.Axis("category"),
        [
            {
                "label": COUNTRIES[country],
                "points": [
                    {"x": k.replace("-", " to "), "y": round(v, 2)}
                    for k, v in by_period.items()
                ],
            }
            for country, by_period in rates.items()
        ],
    )


def prices_chart(prices: Mapping[str, Values]) -> dict[str, object]:
    home = prices[HOME]
    boom = [(y, v) for y, v in home if y <= BREAKS[2]]
    boom_year, boom_top = peak(boom)
    last_year, last = home[-1]
    title = (
        f"Peru's export prices in {last_year} were above their {boom_year} boom peak"
        if last > boom_top
        else f"Peru's export prices are below their {boom_year} boom peak"
    )
    return figures.chart(
        "line",
        figures.Style(
            title,
            "Terms of trade: prices of exports over prices of imports, index "
            "2015 = 100",
            worldbank.SOURCE,
            "",
            0,
        ),
        figures.Axis("year"),
        series(prices),
    )


def investment_chart(shares: Mapping[str, Values]) -> dict[str, object]:
    top_year, top = peak(shares[HOME])
    last_year, last = shares[HOME][-1]
    return figures.chart(
        "line",
        figures.Style(
            f"Peru invests {last:.0f}% of its output, down from {top:.0f}% in "
            f"{top_year}",
            "Gross fixed investment (buildings, machinery and infrastructure) as "
            f"a percent of output (GDP), to {last_year}",
            worldbank.SOURCE,
            "%",
            1,
        ),
        figures.Axis("year"),
        series(shares),
    )


def date_readme(out: Path, year: int) -> None:
    readme = out / "README.md"
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        readme.write_text(
            replication.set_data_date(text, date(year, 12, 31)), encoding="utf-8"
        )


def rounded(by_country: Mapping[str, Values], years: Sequence[int]) -> object:
    return {
        COUNTRIES[c]: {str(y): round(v, 1) for y, v in values if y in years}
        for c, values in by_country.items()
    }


def run(http: httpx2.Client, out: Path) -> dict[str, object]:
    codes = list(COUNTRIES)
    fetched = {
        code: worldbank.indicator(http, code, codes, FIRST, LAST)
        for code in (PER_PERSON, GDP, POPULATION, INVESTMENT, PRICES)
    }
    per_person = fetched[PER_PERSON]
    last = last_common(per_person)
    shares = relative(per_person)
    rates = paces(per_person, last)
    charts = {
        "catch-up": catch_up_chart(shares),
        "pace": pace_chart(rates),
        "prices": prices_chart(fetched[PRICES]),
        "investment": investment_chart(fetched[INVESTMENT]),
    }
    for name, value in charts.items():
        figures.write(out, name, value)
    date_readme(out, last)
    share_now = dict(shares[HOME])[last]
    top_year, top = recovery_peak(shares)
    since = BREAKS[-1]
    result = {
        "last_year": last,
        "per_person_usd_2015": rounded(per_person, [*BREAKS, last]),
        "share_of_chile_pct": rounded(shares, [*BREAKS, top_year, last]),
        "peru_peak_share_of_chile": {"year": top_year, "pct": round(top, 1)},
        "per_person_growth_pct_a_year": {
            COUNTRIES[c]: {k: round(v, 2) for k, v in p.items()}
            for c, p in rates.items()
        },
        "gdp_growth_pct_a_year": {
            COUNTRIES[c]: {
                f"{a}-{b}": round(pace(v, a, b), 2) for a, b in periods(last)
            }
            for c, v in fetched[GDP].items()
        },
        "population_growth_pct_a_year": {
            COUNTRIES[c]: {f"{since}-{last}": round(pace(v, since, last), 2)}
            for c, v in fetched[POPULATION].items()
        },
        "gdp_growth_pct_since": {
            COUNTRIES[c]: {
                str(y): round(pace(v, y - 1, y), 1) for y in range(since + 1, last + 1)
            }
            for c, v in fetched[GDP].items()
        },
        "terms_of_trade": rounded(
            fetched[PRICES], [2007, 2011, 2013, 2016, 2019, 2021, 2024]
        ),
        "investment_pct_of_gdp": rounded(
            fetched[INVESTMENT], [2002, 2008, 2013, 2019, last]
        ),
        "edge_needed_pts_a_year": {
            "target_pct_of_chile": TARGET[0],
            "by": TARGET[1],
            "pts": round(edge_needed(share_now, last), 2),
        },
    }
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    (out / "numbers.json").write_text(text, encoding="utf-8")
    return result


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Chart Peru against Chile, Colombia and Mexico."
    )
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    with httpx2.Client(timeout=60) as http:
        run(http, args.out)
    sys.stdout.write(f"wrote {args.out}\n")


if __name__ == "__main__":
    main()
