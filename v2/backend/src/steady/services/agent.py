"""The options paper agent: fetches each day's NSE option prices, replays its rules from its
first day with the v1 engine (every AGENTS.md limit, fill model and cost), and appends a
snapshot to its journal. End-of-day paper trading: decisions use each day's closing prices
and fill at that close with a modelled spread and slippage."""

import hashlib
import json
import logging
from collections import Counter
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from threading import Lock
from typing import Any
from zoneinfo import ZoneInfo

from fintrade.backtest.data import InMemoryMarketData, option_contract
from fintrade.backtest.engine import BacktestConfig, ReplayEngine, Strategy
from fintrade.backtest.fills import BarFillModel, FillConfig, ProportionalSpread
from fintrade.core.calendar import ExpiryCalendar, TradingCalendar

from steady.agent.conviction import market_of
from steady.agent.policy import ConvictionEntry, DailyExit, next_weekday
from steady.agent.report import (
    account_out,
    closed_out,
    decisions_out,
    market_out,
    open_out,
)
from steady.clock import Clock
from steady.constants import (
    FILE_READY_HOUR,
    FILE_READY_MINUTE,
    KILL_SWITCH_EVENT,
    MARKET_TIMEZONE,
    RUN_EVENT,
)
from steady.domain import AgentEvent, OptionDay
from steady.ports import OptionDataError, OptionDataSource, Store

log = logging.getLogger(__name__)
IST = ZoneInfo(MARKET_TIMEZONE)
MARKET_CLOSE = time(15, 30)
NOT_POSTED_DAYS = 2  # a missing file this recent may just not be posted yet
NOTE = (
    "End-of-day paper trading on NSE's daily F&O file: each day's decision uses that day's "
    "closing prices and fills at that close, moved against the agent by a modelled spread "
    "and slippage, with all charges. Live intraday prices come with the Dhan feed."
)


def weekdays(start: date, end: date) -> list[date]:
    days, day = [], start
    while day <= end:
        if day.weekday() < 5:  # noqa: PLR2004 (Saturday)
            days.append(day)
        day += timedelta(days=1)
    return days


def digest(body: dict[str, Any]) -> str:
    stable = {k: v for k, v in body.items() if k != "ranAt"}
    return hashlib.sha256(json.dumps(stable, sort_keys=True).encode()).hexdigest()


class AgentService:
    def __init__(
        self, source: OptionDataSource, store: Store, clock: Clock, capital: Decimal, start: date
    ) -> None:
        self._source, self._store, self._clock = source, store, clock
        self._capital, self._start = capital, start
        self._lock = Lock()
        self._error = ""

    # --- the journal -------------------------------------------------------------------

    def latest(self) -> dict[str, Any] | None:
        runs = self._store.agent_events(RUN_EVENT)
        return {**runs[-1].body, "killSwitch": self.kill_switch_on()} if runs else None

    def kill_switch_on(self) -> bool:
        changes = self._store.agent_events(KILL_SWITCH_EVENT)
        return bool(changes and changes[-1].body["on"])

    def set_kill_switch(self, on: bool) -> None:
        self._store.append_agent_event(AgentEvent(self._clock(), KILL_SWITCH_EVENT, {"on": on}))

    def _switched_off(self, day: date) -> bool:
        """Was the switch on at that day's market close? Fixed once the day is over, so a
        later replay gives the same history."""
        close = datetime.combine(day, MARKET_CLOSE, tzinfo=IST)
        state = False
        for change in self._store.agent_events(KILL_SWITCH_EVENT):
            if change.at <= close:
                state = bool(change.body["on"])
        return state

    # --- one cycle -----------------------------------------------------------------------

    def cycle(self) -> None:
        with self._lock:
            self._refresh()
            body = self._run()
            runs = self._store.agent_events(RUN_EVENT)
            if not runs or digest(runs[-1].body) != digest(body):
                self._store.append_agent_event(AgentEvent(self._clock(), RUN_EVENT, body))

    def _refresh(self) -> None:
        now = self._clock().astimezone(IST)
        ready = now.time() >= time(FILE_READY_HOUR, FILE_READY_MINUTE)
        last = now.date() if ready else now.date() - timedelta(days=1)
        have = {d.day for d in self._store.stored_option_days()}
        self._error = ""
        for day in weekdays(self._start, last):
            if day in have:
                continue
            try:
                found = self._source.option_day(day)
            except OptionDataError as error:
                self._error = str(error)
                log.warning("option data not fetched: %s", error)
                return
            if found.holiday and (now.date() - day).days < NOT_POSTED_DAYS:
                return  # probably not posted yet: try again on the next run
            self._store.save_option_day(found)

    def _run(self) -> dict[str, Any]:
        stored = self._store.stored_option_days()
        days = [d for d in stored if not d.holiday and d.bars and d.day >= self._start]
        body: dict[str, Any] = {
            "ranAt": self._clock().isoformat(),
            "startDay": self._start.isoformat(),
            "note": NOTE,
            "data": self._health(stored),
        }
        if not days:
            return {**body, "status": "waiting"}
        bars = [b for d in days for b in d.bars]
        expiries = sorted({b.expiry for b in bars})
        future = weekdays(next_weekday(days[-1].day), expiries[-1])
        calendar = ExpiryCalendar(expiries, TradingCalendar([d.day for d in days] + future))
        fills = BarFillModel(FillConfig(), ProportionalSpread())
        entry = ConvictionEntry(self._capital, self._switched_off, fills)
        engine = ReplayEngine(
            InMemoryMarketData(bars),
            Strategy(entry, DailyExit(calendar), fills),
            calendar,
            self._lot_sizes(days),
            BacktestConfig(capital=self._capital, margin_available=self._capital),
        )
        result = engine.run()
        last = {option_contract(b): b for b in days[-1].bars}
        expiry = calendar.entry_expiry(days[-1].day) or expiries[0]
        return {
            **body,
            "status": "running",
            "asOf": days[-1].day.isoformat(),
            "account": account_out(self._capital, result, result.still_open),
            "open": [open_out(t, last, entry.notes) for t in result.still_open],
            "closed": [closed_out(c, entry.notes) for c in reversed(result.closed)],
            "decisions": decisions_out(result, entry.notes),
            "market": market_out(market_of(days[-1].day, last, expiry)),
        }

    @staticmethod
    def _lot_sizes(days: list[OptionDay]) -> dict[date, int | None]:
        seen: dict[date, Counter[int]] = {}
        for day in days:
            for bar in day.bars:
                if bar.lot_size:
                    seen.setdefault(bar.expiry, Counter())[bar.lot_size] += 1
        return {expiry: counts.most_common(1)[0][0] for expiry, counts in seen.items()}

    def _health(self, stored: list[OptionDay]) -> dict[str, Any]:
        trading = [d for d in stored if not d.holiday]
        return {
            "source": "NSE F&O daily file (nsearchives)",
            "daysStored": len(trading),
            "holidays": [d.day.isoformat() for d in stored if d.holiday],
            "lastDay": trading[-1].day.isoformat() if trading else None,
            "fetchedAt": trading[-1].fetched_at.isoformat() if trading else None,
            "error": self._error,
        }
