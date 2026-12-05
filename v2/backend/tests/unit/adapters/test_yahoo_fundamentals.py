"""Annual results from the public fundamentals endpoint."""

from datetime import UTC, datetime
from typing import Any

import httpx2 as httpx
import pytest

from steady.adapters.yahoo_fundamentals import YahooFundamentals, parse_timeseries
from steady.ports import FundamentalsError

NOW = datetime(2026, 12, 5, 10, 0, tzinfo=UTC)


def point(year: int, value: float) -> dict[str, Any]:
    return {"asOfDate": f"{year}-03-31", "reportedValue": {"raw": value}}


def series(key: str, values: dict[int, float]) -> dict[str, Any]:
    return {"meta": {"type": [key]}, key: [point(y, v) for y, v in values.items()]}


PAYLOAD = {
    "timeseries": {
        "result": [
            series(
                "annualTotalRevenue",
                {2021: 80.0, 2022: 90.0, 2023: 100.0, 2024: 110.0, 2025: 125.0, 2026: 140.0},
            ),
            series("annualNetIncome", {2023: 10.0, 2024: 11.0, 2026: 15.0}),
            series("annualOperatingCashFlow", {2023: 8.0, 2024: 9.0, 2025: 10.0, 2026: 12.0}),
            series("annualTotalDebt", {2025: 30.0, 2026: 20.0}),
            {
                "meta": {"type": ["quarterlyTotalRevenue"]},
                "quarterlyTotalRevenue": [
                    {"asOfDate": q, "reportedValue": {"raw": v}}
                    for q, v in (("2026-06-30", 50.0), ("2025-09-30", 60.0), ("2026-09-30", 54.0))
                ],
            },
            {
                "meta": {"type": ["quarterlyNetIncome"]},
                "quarterlyNetIncome": [
                    {"asOfDate": "2025-09-30", "reportedValue": {"raw": 16.0}},
                    {"asOfDate": "2026-09-30", "reportedValue": {"raw": 3.0}},
                ],
            },
            series("annualOrdinarySharesNumber", {2025: 250.0, 2026: 266.0}),
            {
                "meta": {"type": ["annualStockholdersEquity"]},
                "annualStockholdersEquity": [None, point(2026, 100.0)],
            },
        ]
    }
}


def test_keeps_the_quarters_in_order_and_the_latest_share_count():
    f = parse_timeseries(PAYLOAD)
    assert f.quarters == ("2025-09-30", "2026-06-30", "2026-09-30")
    assert f.quarter_revenue == (60.0, 50.0, 54.0)
    assert f.quarter_profit == (16.0, None, 3.0)
    assert f.shares == 266.0


def test_without_quarters_or_shares_those_are_empty():
    only_years = {"timeseries": {"result": [PAYLOAD["timeseries"]["result"][0]]}}
    f = parse_timeseries(only_years)
    assert (f.quarters, f.quarter_profit, f.shares) == ((), (), None)


def test_keeps_the_latest_four_years_and_marks_gaps():
    f = parse_timeseries(PAYLOAD)
    assert f.years == ("2023", "2024", "2025", "2026")
    assert f.revenue == (100.0, 110.0, 125.0, 140.0)
    assert f.profit == (10.0, 11.0, None, 15.0)
    assert (f.debt, f.equity) == (20.0, 100.0)


@pytest.mark.parametrize(
    "payload", [{}, {"timeseries": {"result": [{"meta": {}}]}}, {"timeseries": {"result": []}}]
)
def test_malformed_or_empty_answers_are_errors(payload: dict[str, Any]):
    with pytest.raises(FundamentalsError):
        parse_timeseries(payload)


def source(handler: Any) -> YahooFundamentals:
    return YahooFundamentals(httpx.Client(transport=httpx.MockTransport(handler)), lambda: NOW)


def test_asks_for_the_share_with_the_needed_fields():
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=PAYLOAD)

    assert source(handler).financials("TITAN").years[-1] == "2026"
    url = seen[0].url
    assert url.path.endswith("/TITAN.NS")
    assert url.params["symbol"] == "TITAN.NS"
    assert "annualNetIncome" in url.params["type"]


def test_network_errors_are_retried_once_then_reported():
    calls: list[int] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(1)
        raise httpx.ConnectError("down")

    with pytest.raises(FundamentalsError):
        source(handler).financials("TITAN")
    assert len(calls) == 2


def test_a_reply_that_is_not_json_is_an_error():
    with pytest.raises(FundamentalsError):
        source(lambda request: httpx.Response(200, text="<html>")).financials("TITAN")
