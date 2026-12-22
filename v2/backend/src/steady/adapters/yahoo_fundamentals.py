"""Annual results from Yahoo Finance's public fundamentals endpoint (unofficial stopgap)."""

from datetime import UTC, datetime, timedelta
from typing import Any

import httpx2 as httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt

from steady.adapters.yahoo import ticker
from steady.clock import Clock
from steady.constants import (
    CASH_FLOW_KEY,
    DEBT_KEY,
    EQUITY_KEY,
    FUNDAMENTAL_KEYS,
    FUNDAMENTALS_START,
    PRICE_FETCH_ATTEMPTS,
    PROFIT_KEY,
    QUALITY_YEARS,
    QUARTER_PROFIT_KEY,
    QUARTER_REVENUE_KEY,
    REVENUE_KEY,
    SHARES_KEY,
    YAHOO_FUNDAMENTALS_URL,
)
from steady.core.quality import Financials
from steady.ports import FundamentalsError


def parse_timeseries(payload: Any) -> Financials:  # noqa: ANN401 - JSON from outside
    """The latest few fiscal years, keyed by the year the fiscal year ends in, and the latest
    quarters, keyed by the quarter's end date."""
    try:
        series: dict[str, dict[str, float]] = {}
        for result in payload["timeseries"]["result"]:
            key = result["meta"]["type"][0]
            series[key] = {
                point["asOfDate"]: float(point["reportedValue"]["raw"])
                for point in result.get(key) or []
                if point
            }
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise FundamentalsError("Unexpected response from the results source") from error
    annual = {key: {day[:4]: v for day, v in values.items()} for key, values in series.items()}
    years = tuple(sorted(annual.get(REVENUE_KEY, {}))[-QUALITY_YEARS:])
    if not years:
        raise FundamentalsError("The results source returned no annual results")

    def pick(key: str) -> tuple[float | None, ...]:
        return tuple(annual.get(key, {}).get(year) for year in years)

    quarters = tuple(sorted(series.get(QUARTER_REVENUE_KEY, {})))
    shares = series.get(SHARES_KEY, {})
    return Financials(
        years=years,
        revenue=pick(REVENUE_KEY),
        profit=pick(PROFIT_KEY),
        cash_flow=pick(CASH_FLOW_KEY),
        debt=pick(DEBT_KEY)[-1],
        equity=pick(EQUITY_KEY)[-1],
        quarters=quarters,
        quarter_revenue=tuple(series[QUARTER_REVENUE_KEY][q] for q in quarters),
        quarter_profit=tuple(series.get(QUARTER_PROFIT_KEY, {}).get(q) for q in quarters),
        shares=shares[max(shares)] if shares else None,
    )


class YahooFundamentals:
    def __init__(self, client: httpx.Client, clock: Clock) -> None:
        self._client = client
        self._clock = clock

    @retry(
        stop=stop_after_attempt(PRICE_FETCH_ATTEMPTS),
        retry=retry_if_exception_type(httpx.HTTPError),
        reraise=True,
    )
    def _fetch(self, symbol: str) -> Any:  # noqa: ANN401 - JSON from outside
        name = ticker(symbol)
        start = datetime.fromisoformat(FUNDAMENTALS_START).replace(tzinfo=UTC)
        response = self._client.get(
            YAHOO_FUNDAMENTALS_URL.format(ticker=name),
            params={
                "symbol": name,
                "type": ",".join(FUNDAMENTAL_KEYS),
                "period1": int(start.timestamp()),
                "period2": int((self._clock() + timedelta(days=1)).timestamp()),
            },
        )
        response.raise_for_status()
        return response.json()

    def financials(self, symbol: str) -> Financials:
        try:
            return parse_timeseries(self._fetch(symbol))
        except (httpx.HTTPError, ValueError) as error:
            raise FundamentalsError(f"Could not fetch results for {symbol}") from error
