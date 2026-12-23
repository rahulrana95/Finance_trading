"""Live last-traded prices from Dhan's market feed (DhanHQ API v2).

Symbols map to Dhan security ids through Dhan's public scrip master (NSE, equity, EQ
series), loaded once. Prices come in batches of up to 1,000 stocks, one request a second.
The client id and access token come from STEADY_DHAN_* settings and are sent only to Dhan;
they never appear in errors or logs (AGENTS.md section 7).
"""

import csv
import io
import time
from collections.abc import Callable
from datetime import datetime

import httpx2 as httpx

from steady.clock import Clock
from steady.constants import (
    DHAN_BATCH,
    DHAN_COL_EXCHANGE,
    DHAN_COL_ID,
    DHAN_COL_SEGMENT,
    DHAN_COL_SERIES,
    DHAN_COL_SYMBOL,
    DHAN_EQUITY_SEGMENT,
    DHAN_EQUITY_SERIES,
    DHAN_EXCHANGE,
    DHAN_LTP_URL,
    DHAN_NAME,
    DHAN_SCRIP_MASTER_URL,
    DHAN_SECONDS_BETWEEN_CALLS,
    DHAN_SEGMENT,
    DHAN_TIMEOUT_SECONDS,
)
from steady.ports import QuoteError
from steady.signals.model import Quote


def parse_scrip_master(text: str) -> dict[str, int]:
    """NSE equity (EQ series) symbol -> Dhan security id."""
    ids: dict[str, int] = {}
    for row in csv.DictReader(io.StringIO(text)):
        if (
            row.get(DHAN_COL_EXCHANGE) == DHAN_EXCHANGE
            and row.get(DHAN_COL_SEGMENT) == DHAN_EQUITY_SEGMENT
            and row.get(DHAN_COL_SERIES) == DHAN_EQUITY_SERIES
        ):
            ids[row[DHAN_COL_SYMBOL]] = int(row[DHAN_COL_ID])
    if not ids:
        raise QuoteError("Dhan's instrument list had no NSE equities")
    return ids


def new_dhan_client() -> httpx.Client:
    return httpx.Client(timeout=DHAN_TIMEOUT_SECONDS)


class DhanQuotes:
    name = DHAN_NAME

    def __init__(
        self,
        client: httpx.Client,
        client_id: str,
        access_token: str,
        clock: Clock,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._client, self._clock, self._sleep = client, clock, sleep
        self._headers = {
            "access-token": access_token,
            "client-id": client_id,
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        self._ids: dict[str, int] | None = None

    def _security_ids(self) -> dict[str, int]:
        if self._ids is None:
            try:
                response = self._client.get(DHAN_SCRIP_MASTER_URL)
                response.raise_for_status()
            except httpx.HTTPError as error:
                raise QuoteError("Could not load Dhan's instrument list") from error
            self._ids = parse_scrip_master(response.text)
        return self._ids

    def quotes(self, symbols: list[str]) -> dict[str, Quote]:
        ids = self._security_ids()
        wanted = {ids[s]: s for s in symbols if s in ids}
        keys = list(wanted)
        out: dict[str, Quote] = {}
        for start in range(0, len(keys), DHAN_BATCH):
            if start:
                self._sleep(DHAN_SECONDS_BETWEEN_CALLS)
            batch = keys[start : start + DHAN_BATCH]
            out |= self._batch(batch, wanted, self._clock())
        return out

    def _batch(self, batch: list[int], wanted: dict[int, str], at: datetime) -> dict[str, Quote]:
        try:
            response = self._client.post(
                DHAN_LTP_URL, json={DHAN_SEGMENT: batch}, headers=self._headers
            )
            response.raise_for_status()
            data = response.json()["data"][DHAN_SEGMENT]
        except httpx.HTTPStatusError as error:
            raise QuoteError(
                f"Dhan refused the price request (HTTP {error.response.status_code})"
            ) from error
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as error:
            raise QuoteError("Unexpected answer from Dhan's price feed") from error
        out: dict[str, Quote] = {}
        for key, row in data.items():
            symbol = wanted.get(int(key))
            price = row.get("last_price") if isinstance(row, dict) else None
            if symbol and isinstance(price, int | float) and price > 0:
                out[symbol] = Quote(symbol, float(price), at)
        return out
