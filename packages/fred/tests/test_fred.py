import fred
import httpx2
import pytest


def test_a_series_skips_empty_days_and_retries_the_throttling_404(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(fred, "PAUSES", (0, 0))
    body = "observation_date,DGS30\n2026-01-01,.\n2026-01-02,4.84\n2026-01-05,\n"
    answers = iter([httpx2.Response(404), httpx2.Response(200, text=body)])
    http = httpx2.Client(transport=httpx2.MockTransport(lambda _: next(answers)))

    assert fred.series(http, "DGS30", "2026-01-01") == [("2026-01-02", 4.84)]


def test_a_404_that_outlasts_the_retries_raises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(fred, "PAUSES", (0, 0))
    http = httpx2.Client(transport=httpx2.MockTransport(lambda _: httpx2.Response(404)))

    with pytest.raises(httpx2.HTTPStatusError):
        fred.series(http, "NOPE", "2026-01-01")
