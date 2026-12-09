from typing import TYPE_CHECKING

import peru_universities_rankings as study
import pytest


if TYPE_CHECKING:
    from pathlib import Path


def record(tmp_path: Path) -> study.Record:
    (tmp_path / "universities.csv").write_text(
        "code,name,short,display,management,licence,department,openalex\n"
        "001,UNMSM,UNMSM,San Marcos,public,granted,Lima,I1\n"
        "002,UCV,UCV,César Vallejo,private,granted,La Libertad,I2\n"
        "003,UPCH,UPCH,Cayetano Heredia,private,granted,Lima,I3\n",
        "utf-8",
    )
    (tmp_path / "output.csv").write_text(
        "code,articles,core,top10\n001,100,50,10\n002,300,30,60\n003,50,40,6\n",
        "utf-8",
    )
    return study.Record(tmp_path)


def test_top10_title_names_the_leader_that_loses_core(tmp_path: Path) -> None:
    leiden = {
        "UNMSM": {"p": "10", "pp_top10": "5.0"},
        "UCV": {"p": "20", "pp_top10": "4.0"},
        "UPCH": {"p": "5", "pp_top10": "8.0"},
    }
    # UCV leads by every-citation share (60/300 = 20%), UPCH under Leiden.
    assert study.top10_title(record(tmp_path), leiden) == (
        "César Vallejo leads Peru in highly cited articles until only "
        "citations from core journals count"
    )


def test_top10_title_fails_when_the_leader_keeps_first(tmp_path: Path) -> None:
    leiden = {"UCV": {"p": "20", "pp_top10": "8.0"}}
    with pytest.raises(ValueError, match="leader changes"):
        study.top10_title(record(tmp_path), leiden)


def test_citing_title_picks_the_ends() -> None:
    shares = {
        "UCV": {"core": {"pct": 9.0, "low": 8.0, "high": 10.0}},
        "UPCH": {"core": {"pct": 72.0, "low": 70.0, "high": 74.0}},
    }
    assert study.citing_title(shares) == (
        "Works citing UPCH are 8 times as likely to be in core journals as "
        "those citing UCV"
    )
