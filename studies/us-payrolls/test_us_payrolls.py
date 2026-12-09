import json

from datetime import date
from pathlib import Path

import bls
import httpx2
import pytest
import replication
import us_payrolls


FIXTURE = Path(__file__).parents[2] / "packages" / "bls" / "tests" / "fixtures"


def _client(revise: dict[str, str] | None = None) -> bls.BlsClient:
    """A client answering the 2025-26 payrolls fixture, with `revise` overriding
    a month's level by its `YYYY-Mnn` key."""
    body = json.loads((FIXTURE / "payrolls.json").read_text(encoding="utf-8"))
    data = body["Results"]["series"][0]["data"]
    for row in data:
        row["value"] = (revise or {}).get(
            f"{row['year']}-{row['period']}", row["value"]
        )
    # 2019 gives the pace the chart compares with: 165,000 jobs a month.
    data.extend(
        {
            "year": "2019",
            "period": f"M{month:02d}",
            "value": str(150000 + 165 * month),
            "footnotes": [{}],
        }
        for month in range(1, 13)
    )

    def answer(request: httpx2.Request) -> httpx2.Response:
        if json.loads(request.content)["endyear"] == "2026":
            return httpx2.Response(200, json=body)
        empty = {"seriesID": bls.PAYROLLS, "data": []}
        return httpx2.Response(
            200, json={"status": "REQUEST_SUCCEEDED", "Results": {"series": [empty]}}
        )

    return bls.BlsClient(transport=httpx2.MockTransport(answer))


def test_a_rerun_matches_every_posted_month_and_dates_the_readme(
    tmp_path: Path,
) -> None:
    (tmp_path / "README.md").write_text("---\ndata: 2026-09-30\n---\n", "utf-8")

    numbers = us_payrolls.run(_client(), tmp_path, date(2026, 11, 20))

    assert numbers["revised_since_post"] == []
    assert numbers["latest"] == {
        "period": "2026-10",
        "value": 165000,
        "preliminary": True,
    }
    assert "data: 2026-10-31" in (tmp_path / "README.md").read_text("utf-8")
    chart = json.loads((tmp_path / "payrolls.json").read_text("utf-8"))
    assert chart["view"] == "2026-01"
    assert chart["series"][0]["points"][-1]["x"] == "2026-10"
    assert chart["references"] == [{"y": 165000, "label": "Average of 2019"}]


def test_a_revised_month_is_listed_with_the_posted_and_current_change(
    tmp_path: Path,
) -> None:
    # September 159128 + 5 lifts September's change by 5,000 and cuts October's.
    numbers = us_payrolls.run(
        _client({"2026-M09": "159133"}), tmp_path, date(2026, 11, 20)
    )

    assert numbers["revised_since_post"] == [
        {"period": "2026-09", "posted": 60000, "now": 65000},
        {"period": "2026-10", "posted": 165000, "now": 160000},
    ]


def _years(base: float, latest: list[float]) -> list[replication.Point]:
    """Twelve months of 2019 at `base` jobs, then the months of 2026 in `latest`."""
    return [replication.Point(f"2019-{m:02d}", base) for m in range(1, 13)] + [
        replication.Point(f"2026-{m:02d}", v) for m, v in enumerate(latest, start=1)
    ]


@pytest.mark.parametrize(
    ("base", "latest", "title"),
    [
        pytest.param(
            100000,
            [30000] * 11,
            "US employers added 30,000 jobs a month so far in 2026,"
            " under half the 2019 pace",
            id="a partial year, under half",
        ),
        pytest.param(
            100000,
            [70000] * 12,
            "US employers added 70,000 jobs a month in 2026, below the 2019 pace",
            id="a full year, below",
        ),
        pytest.param(
            100000,
            [105000] * 3,
            "US employers added 105,000 jobs a month so far in 2026,"
            " about as fast as the 2019 pace",
            id="about as fast",
        ),
        pytest.param(
            100000,
            [250000] * 3,
            "US employers added 250,000 jobs a month so far in 2026,"
            " more than twice the 2019 pace",
            id="more than twice",
        ),
        pytest.param(
            100000,
            [-20000] * 3,
            "US employers cut 20,000 jobs a month so far in 2026,"
            " a reversal of the 2019 pace",
            id="a loss",
        ),
    ],
)
def test_the_title_gives_the_years_average_against_the_2019_pace(
    base: float, latest: list[float], title: str
) -> None:
    assert us_payrolls.chart(_years(base, latest)).title == title


def test_the_pace_line_is_the_2019_average_to_the_thousand() -> None:
    chart = us_payrolls.chart(_years(165432, [1000]))

    assert chart.references == (("Average of 2019", 165000),)
