import bvl_liquidity as liquidity
import numpy as np
import pandas as pd
import pytest


def test_time_effects_recover_year_effects_on_an_unbalanced_panel() -> None:
    rng = np.random.default_rng(7)
    year_effect = {2000: 0.0, 2001: 1.0, 2002: -0.5, 2003: 2.0}
    rows = []
    for unit in range(40):
        # Units enter and leave at different years, and each has its own level,
        # as a dollar stock's ratio sits a constant factor from a sol stock's.
        level = rng.normal(0, 3)
        first = int(rng.integers(2000, 2003))
        for year in range(first, int(rng.integers(first + 1, 2004)) + 1):
            for _ in range(3):
                value = level + year_effect[year] + rng.normal(0, 0.01)
                rows.append((unit, year, value))
    frame = pd.DataFrame(rows, columns=["unit", "year", "value"])

    effects = liquidity.time_effects(frame["value"], frame["unit"], frame["year"])

    expected = pd.Series(year_effect)
    expected -= expected.mean()
    assert effects.to_numpy() == pytest.approx(expected.to_numpy(), abs=0.02)


def test_days_traded_counts_each_stock_against_the_years_market_days() -> None:
    quotes = pd.DataFrame(
        {
            "date": pd.to_datetime(
                ["2024-12-30", "2025-01-02", "2025-01-03", "2025-01-06", "2025-01-03"]
            ),
            "ticker": ["AAAC1", "AAAC1", "AAAC1", "AAAC1", "BBBC1"],
        }
    )

    days = liquidity.days_traded(quotes, 2025)

    assert days == {"year": 2025, "market_days": 3, "stocks": {"AAAC1": 3, "BBBC1": 1}}


def test_coverage_title_states_the_rare_share() -> None:
    title = liquidity.coverage_title(0.63, 2025)
    assert "63%" in title and "2025" in title and "fifth" in title


def test_illiquidity_title_claims_only_what_the_effects_show() -> None:
    assert (
        liquidity.illiquidity_title(0.077, -0.239, 1996, 2025)
        == "A trade moves prices no further in 2025 than it did in 1996"
    )
    assert "further in 2025" in liquidity.illiquidity_title(0.077, 0.5, 1996, 2025)
