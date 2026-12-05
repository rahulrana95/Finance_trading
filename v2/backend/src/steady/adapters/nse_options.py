"""Nifty option prices for one day from NSE's F&O file (the official daily bhavcopy).

Downloading and parsing are the v1 engine's own tested code (fintrade.adapters.nse); this
adapter keeps only Nifty options whose expiry is within AGENT_HORIZON_DAYS.
"""

import time
from collections.abc import Callable
from datetime import date, timedelta

import httpx
from fintrade.adapters.nse.bhavcopy import BhavcopyFetcher
from fintrade.adapters.nse.bhavcopy_parser import parse_bhavcopy
from fintrade.core.bars import ContractKind
from fintrade.core.errors import DataError

from steady.clock import Clock
from steady.constants import AGENT_HORIZON_DAYS
from steady.domain import OptionDay
from steady.ports import OptionDataError

TIMEOUT_SECONDS = 30.0
BROWSER_AGENT = "Mozilla/5.0"


def new_nse_client() -> httpx.Client:
    return httpx.Client(timeout=TIMEOUT_SECONDS, headers={"User-Agent": BROWSER_AGENT})


class NseOptionDays:
    def __init__(
        self, client: httpx.Client, clock: Clock, sleep: Callable[[float], None] = time.sleep
    ) -> None:
        self._fetcher = BhavcopyFetcher(client, sleep)
        self._clock = clock

    def option_day(self, day: date) -> OptionDay:
        try:
            fetched = self._fetcher.fetch(day)
            if fetched.content is None:  # 404: a holiday, or a file not posted yet
                return OptionDay(day, (), True, self._clock())
            bars = parse_bhavcopy(fetched.content, day)
        except DataError as error:  # network failures arrive wrapped as DataError
            raise OptionDataError(f"No NSE F&O file for {day}: {error}") from error
        last = day + timedelta(days=AGENT_HORIZON_DAYS)
        kept = tuple(b for b in bars if b.kind is ContractKind.OPTION and b.expiry <= last)
        return OptionDay(day, kept, False, self._clock())
