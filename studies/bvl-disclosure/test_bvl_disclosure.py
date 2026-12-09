import bvl_disclosure as disclosure
import pandas as pd
import pytest


@pytest.mark.parametrize(
    ("kind", "expected"),
    [
        ("INFORMACION FINANCIERA", "results"),
        ("14. DISTRIBUCIÓN DE UTILIDADES", "dividends"),
        ("PAGO DE DIVIDENDOS", "dividends"),
        ("FUSION DE LA EMPRESA", "capital"),
        ("CAMBIO DE DIRECTORES", "governance"),
        ("SANCIONADOR IMPONE MULTA", "legal"),
        ("ACLARACION DE PRENSA", "news"),
        ("OTRAS CIRCUNSTANCIAS", "other"),
        ("SOMETHING ELSE", "unclassified"),
    ],
)
def test_a_kind_lands_in_its_topic_whatever_the_numbering(
    kind: str, expected: str
) -> None:
    assert disclosure.topic(kind) == expected


@pytest.mark.parametrize(
    ("offset", "words"),
    [
        (-3, "3 days before a filing"),
        (-1, "1 days before a filing"),
        (0, "on the day of a filing"),
        (1, "the day after a filing"),
        (4, "4 days after a filing"),
    ],
)
def test_a_day_offset_reads_in_words(offset: int, words: str) -> None:
    assert disclosure.day_after(offset) == words


def _signed(low: float, high: float) -> dict[str, float]:
    return {"excess": (low + high) / 2, "low": low, "high": high}


def test_run_up_title_names_the_topics_with_a_run_up() -> None:
    none = disclosure.run_up_title({"results": _signed(-0.4, -0.1)})
    some = disclosure.run_up_title(
        {"results": _signed(-0.4, -0.1), "news": _signed(0.1, 0.5)}
    )
    assert none == "No topic's price moved toward the news before the filing"
    assert "news" in some


def test_gap_title_picks_the_first_year_at_least_nine_in_ten() -> None:
    same_day = pd.Series(
        [0.38, 0.35, 0.64, 0.91, 0.93],
        index=[2010, 2011, 2014, 2015, 2016],
    )
    assert disclosure.gap_title(same_day) == (
        "Since 2015 at least nine in ten filings come on the day of the decision"
    )


def test_gap_title_falls_back_when_no_year_reaches_nine_in_ten() -> None:
    same_day = pd.Series([0.5, 0.6], index=[2020, 2021])
    assert disclosure.gap_title(same_day) == (
        "Share of filings made on the day of the decision, by year"
    )
