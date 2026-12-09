"""How liquid the BVL has been since 1996, in measures that need no currency.

The API reports a traded amount without its currency, and BVL stocks trade in
soles or US dollars, so totals across stocks are not comparable. Each measure
here compares a stock only with itself or counts days and stocks:

- coverage: the share of market days a stock traded, between its first and
  last trade;
- active stocks: how many local stocks traded in a year;
- illiquidity: the Amihud ratio |return| / amount, averaged per stock and
  month. A currency multiplies a stock's ratio by a constant, so a stock fixed
  effect removes it; the yearly effects that remain trace the market.
"""

from pathlib import Path

import figures
import numpy as np
import pandas as pd

from bvl import panel, study
from bvl.study import SOURCE


# MSCI's review of Peru's Emerging Markets status, from its press releases.
MSCI_MARKS = {
    "2015-08-03": "MSCI consults on Frontier",
    "2015-09-30": "Peru kept, on review",
    "2016-06-14": "Peru stays Emerging",
}


def coverage_by_year(quotes: pd.DataFrame) -> pd.DataFrame:
    """Per year: active stocks, and the median and spread of their coverage."""
    days = panel.market_days(quotes)
    spans = quotes.groupby("ticker")["date"].agg(first="min", last="max")
    stock_years = (
        quotes.assign(year=quotes["date"].dt.year)
        .groupby(["ticker", "year"])
        .size()
        .rename("traded")
        .reset_index()
        .join(spans, on="ticker")
    )
    year = stock_years["year"].astype(str)
    lower = np.maximum(stock_years["first"], pd.to_datetime(year + "-01-01"))
    upper = np.minimum(stock_years["last"], pd.to_datetime(year + "-12-31"))
    possible = days.searchsorted(upper, side="right") - days.searchsorted(lower)
    stock_years["coverage"] = stock_years["traded"] / possible
    coverage = stock_years.groupby("year")["coverage"]
    return pd.DataFrame(
        {
            "stocks": coverage.size(),
            "median_coverage": coverage.median(),
            "daily_share": coverage.agg(lambda c: (c >= 0.8).mean()),
            "rare_share": coverage.agg(lambda c: (c < 0.2).mean()),
        }
    )


def days_traded(quotes: pd.DataFrame, year: int) -> dict[str, object]:
    """The year's market days, and the days each local stock traded in it."""
    in_year = quotes[quotes["date"].dt.year == year]
    stocks = in_year.groupby("ticker").size().sort_values(ascending=False)
    return {
        "year": year,
        "market_days": int(in_year["date"].nunique()),
        "stocks": {ticker: int(days) for ticker, days in stocks.items()},
    }


def time_effects(
    values: pd.Series, units: pd.Series, periods: pd.Series, iterations: int = 200
) -> pd.Series:
    """Period effects of `values` net of a unit effect, by alternating projections.

    Solves the two-way fixed effects model value = unit + period + error on an
    unbalanced panel. The effects are centred on their mean.
    """
    period_effect = pd.Series(0.0, index=pd.unique(periods))
    for _ in range(iterations):
        unit_effect = (values - periods.map(period_effect)).groupby(units).mean()
        updated = (values - units.map(unit_effect)).groupby(periods).mean()
        change = float((updated - period_effect.reindex(updated.index)).abs().max())
        period_effect = updated
        if change < 1e-10:
            break
    return (period_effect - period_effect.mean()).sort_index()


def illiquidity_by_year(amihud: pd.DataFrame) -> pd.Series:
    """Yearly log illiquidity relative to the mean year, net of stock effects."""
    years = amihud["month"].dt.year.rename("year")
    return time_effects(np.log(amihud["amihud"]), amihud["ticker"], years)


def msci_shift(monthly: pd.Series) -> dict[str, float]:
    """Mean monthly illiquidity in the year before the consultation and after."""
    before = monthly.loc["2014-08":"2015-07"].mean()
    during = monthly.loc["2015-08":"2016-06"].mean()
    after = monthly.loc["2016-07":"2017-06"].mean()
    return {
        "before_2014_08_to_2015_07": round(float(before), 3),
        "review_2015_08_to_2016_06": round(float(during), 3),
        "after_2016_07_to_2017_06": round(float(after), 3),
    }


def active_stocks_title(ratio: float, first_year: int) -> str:
    return (
        f"The number of Peruvian stocks that trade has fallen by "
        f"{1 - ratio:.0%} since {first_year}"
    )


def coverage_title(rare_share: float, last_year: int) -> str:
    return (
        f"{rare_share:.0%} of {last_year} stocks traded on under a fifth of market days"
    )


def illiquidity_title(
    first_effect: float, last_effect: float, first_year: int, last_year: int
) -> str:
    if last_effect <= first_effect:
        return (
            f"A trade moves prices no further in {last_year} than it did in"
            f" {first_year}"
        )
    return f"A trade moves prices further in {last_year} than it did in {first_year}"


def run(db: Path, out: Path) -> dict[str, object]:
    quotes = panel.local_quotes(db)
    coverage = coverage_by_year(quotes)
    amihud = panel.monthly_amihud(quotes)
    yearly = illiquidity_by_year(amihud)
    monthly = time_effects(np.log(amihud["amihud"]), amihud["ticker"], amihud["month"])
    monthly.index = pd.PeriodIndex(monthly.index).to_timestamp()
    complete = coverage.loc[coverage.index < pd.Timestamp.today().year]
    yearly_full = yearly.loc[yearly.index < pd.Timestamp.today().year]
    stocks = complete["stocks"]
    shift = msci_shift(monthly)
    review = np.exp(
        shift["review_2015_08_to_2016_06"] - shift["before_2014_08_to_2015_07"]
    )

    year, month = figures.Axis("year"), figures.Axis("month")
    figures.lines(
        out,
        "active-stocks",
        {"Local stocks that traded": complete["stocks"]},
        figures.Style(
            active_stocks_title(stocks.iloc[-1] / stocks.iloc[0], stocks.index[0]),
            "Local stocks that traded at least once in the year",
            SOURCE,
            unit="stocks",
        ),
        year,
    )
    figures.lines(
        out,
        "coverage",
        {
            "Traded on 80% or more of days": complete["daily_share"] * 100,
            "Traded on under 20% of days": complete["rare_share"] * 100,
        },
        figures.Style(
            coverage_title(complete["rare_share"].iloc[-1], complete.index[-1]),
            "Percent of the stocks that traded in the year, by the share of market"
            " days they traded on, counted between a stock's first and last trade",
            SOURCE,
            unit="%",
            decimals=1,
        ),
        year,
    )
    illiquidity = (
        "Fixed-effect measure of how far a trade moves a stock's price: 0 is the"
        " average month, 0.7 means twice the move. Higher means a thinner market."
    )
    figures.lines(
        out,
        "illiquidity",
        {
            "Monthly": monthly,
            "12-month mean": monthly.rolling(12, min_periods=6).mean(),
        },
        figures.Style(
            illiquidity_title(
                yearly.iloc[0],
                yearly_full.iloc[-1],
                yearly.index[0],
                yearly_full.index[-1],
            ),
            illiquidity,
            SOURCE,
            decimals=2,
        ),
        month,
        span=("2015-08-03", "2016-06-14", "MSCI review"),
    )

    window = monthly.loc["2014-01":"2017-12"]
    figures.lines(
        out,
        "illiquidity-msci",
        {"Monthly": window},
        figures.Style(
            f"While MSCI weighed demoting Peru, a trade moved Lima prices "
            f"{figures.times(float(review))} as far as the year before",
            illiquidity,
            SOURCE,
            decimals=2,
        ),
        month,
        marks=MSCI_MARKS,
    )

    numbers: dict[str, object] = {
        "first_day": quotes["date"].min().date().isoformat(),
        "last_day": quotes["date"].max().date().isoformat(),
        "local_tickers": int(quotes["ticker"].nunique()),
        "stock_months": len(amihud),
        "coverage_by_year": study.records(complete.round(3)),
        "days_traded": days_traded(quotes, int(stocks.index[-1])),
        "illiquidity_by_year": study.records(yearly.round(3).rename("effect")),
        "msci": shift,
    }
    study.write_numbers(out, numbers)
    return numbers


if __name__ == "__main__":
    study.main(run, Path(__file__).parent)
