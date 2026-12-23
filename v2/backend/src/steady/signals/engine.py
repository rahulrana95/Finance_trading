"""Runs every 5 minutes in market hours: exits for open paper trades, then new buys.

Order of work each check (AGENTS.md section 2): exits first (always allowed), then new buys
only if the kill switch is off and prices are fresh, each through the pre-trade check.
Every check, buy (taken or refused) and exit is appended to the event log.
"""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from steady.clock import Clock
from steady.constants import (
    EMA_SLOW,
    EXIT_SIGNAL,
    EXIT_STOP,
    EXIT_TARGET,
    EXIT_TIME,
    HORIZON_LABELS,
    HORIZON_MAX_DAYS,
    MARKET_CLOSE,
    MARKET_OPEN,
    MARKET_TIMEZONE,
    MSG_FEED_OFF,
    MSG_KILL_SWITCH,
    MSG_MARKET_CLOSED,
    MSG_STALE,
    SIGNAL_BUY_EVENT,
    SIGNAL_CHECK_EVENT,
    SIGNAL_EXIT_EVENT,
    SIGNALS_BAR_HISTORY,
    SIGNALS_DAILY_INTERVAL,
    SIGNALS_MARKET_SYMBOL,
    SIGNALS_MAX_QUOTE_AGE_SECONDS,
    SIGNALS_RECENT_CLOSED,
)
from steady.domain import AgentEvent, Candle, Listing
from steady.ports import CandleError, CandleSource, QuoteError, QuoteSource, Store
from steady.signals.book import accuracy, replay, trade_from, trade_id
from steady.signals.costs import order_costs
from steady.signals.guard import Market, Order, check
from steady.signals.indicators import sma
from steady.signals.model import Quote, Trade
from steady.signals.rules import RULES, Rule, View

log = logging.getLogger(__name__)
TZ = ZoneInfo(MARKET_TIMEZONE)
SATURDAY = 5
RULE_BY_HORIZON = {r.horizon: r for r in RULES}


def in_market_hours(local: datetime) -> bool:
    return local.weekday() < SATURDAY and time(*MARKET_OPEN) <= local.time() <= time(*MARKET_CLOSE)


def trading_days_between(start: date, end: date) -> int:
    """Weekdays after `start` up to and including `end` (holidays count as trading days)."""
    days, day = 0, start
    while day < end:
        day += timedelta(days=1)
        days += day.weekday() < SATURDAY
    return days


@dataclass(frozen=True)
class EngineConfig:
    capital: float
    universe: tuple[Listing, ...]
    kill_switch: Callable[[], bool]


class SignalEngine:
    def __init__(
        self,
        quotes: QuoteSource | None,
        candles: CandleSource,
        store: Store,
        clock: Clock,
        config: EngineConfig,
    ) -> None:
        self._quotes, self._candles, self._store, self._clock = quotes, candles, store, clock
        self._config = config
        self._bars: dict[str, list[Candle]] = {}
        self._bars_day: date | None = None
        self._last_quotes: dict[str, Quote] = {}

    # ------------------------------------------------------------------ data

    def _daily_bars(self, today: date) -> None:
        """Completed daily bars (before today) for every stock and Nifty, once a day."""
        if self._bars_day == today:
            return
        bars: dict[str, list[Candle]] = {}
        for symbol in [*(s.symbol for s in self._config.universe), SIGNALS_MARKET_SYMBOL]:
            try:
                got = self._candles.candles(symbol, SIGNALS_DAILY_INTERVAL)
            except CandleError:
                log.warning("No daily bars for %s", symbol)
                continue
            bars[symbol] = [b for b in got if b.at.date() < today][-SIGNALS_BAR_HISTORY:]
        self._bars, self._bars_day = bars, today

    def _market_up(self) -> bool:
        closes = [b.close for b in self._bars.get(SIGNALS_MARKET_SYMBOL, [])]
        return len(closes) >= EMA_SLOW and closes[-1] > sma(closes, EMA_SLOW)

    def trades(self) -> list[Trade]:
        return replay(
            self._store.agent_events(SIGNAL_BUY_EVENT), self._store.agent_events(SIGNAL_EXIT_EVENT)
        )

    def _append(self, kind: str, at: datetime, body: dict[str, Any]) -> None:
        self._store.append_agent_event(AgentEvent(at, kind, body))

    # ------------------------------------------------------------------ the check

    def tick(self) -> dict[str, Any]:
        now = self._clock()
        local = now.astimezone(TZ)
        if not in_market_hours(local):
            return {"status": MSG_MARKET_CLOSED}
        if self._quotes is None:
            return self._checked(now, {"status": MSG_FEED_OFF})
        listings = {s.symbol: s for s in self._config.universe}
        try:
            quotes = self._quotes.quotes(list(listings))
        except QuoteError as error:
            return self._checked(now, {"status": str(error)})
        self._last_quotes = quotes
        self._daily_bars(local.date())
        market_up = self._market_up()
        closed = self._exits(now, local.date(), quotes, market_up)
        stale = not quotes or any(
            (now - q.at).total_seconds() > SIGNALS_MAX_QUOTE_AGE_SECONDS for q in quotes.values()
        )
        kill = self._config.kill_switch()
        opened, refused = self._buys(now, local.date(), quotes, listings, market_up, kill, stale)
        status = MSG_KILL_SWITCH if kill else MSG_STALE if stale else "ok"
        return self._checked(
            now,
            {
                "status": status,
                "quotes": len(quotes),
                "bars": len(self._bars),
                "marketUp": market_up,
                "opened": opened,
                "refused": refused,
                "closed": closed,
            },
        )

    def _checked(self, now: datetime, body: dict[str, Any]) -> dict[str, Any]:
        self._append(SIGNAL_CHECK_EVENT, now, body)
        return body

    def _view(self, symbol: str, price: float, market_up: bool) -> View | None:
        bars = self._bars.get(symbol)
        return View(bars, price, market_up) if bars else None

    def _exits(self, now: datetime, today: date, quotes: dict[str, Quote], market_up: bool) -> int:
        closed = 0
        for t in self.trades():
            quote = quotes.get(t.symbol)
            # delivery only: never closed on the day it opened (no intraday)
            if not t.is_open or quote is None or t.opened_on >= today:
                continue
            reason, detail = self._exit_reason(t, quote.price, today, market_up)
            if reason is None:
                continue
            value = quote.price * t.shares
            self._append(
                SIGNAL_EXIT_EVENT,
                now,
                {
                    "tradeId": t.trade_id,
                    "symbol": t.symbol,
                    "price": quote.price,
                    "reason": reason,
                    "detail": detail,
                    "costs": round(order_costs(value, buy=False), 2),
                },
            )
            closed += 1
        return closed

    def _exit_reason(
        self, t: Trade, price: float, today: date, market_up: bool
    ) -> tuple[str | None, str]:
        if price <= t.stop:
            return EXIT_STOP, f"Price {price:,.2f} at or below the stop {t.stop:,.2f}"
        if price >= t.target:
            return EXIT_TARGET, f"Price {price:,.2f} reached the target {t.target:,.2f}"
        held = trading_days_between(t.opened_on, today)
        if held >= HORIZON_MAX_DAYS[t.horizon]:
            return EXIT_TIME, f"Held {held} trading days, the limit for this horizon"
        view = self._view(t.symbol, price, market_up)
        rule: Rule = RULE_BY_HORIZON[t.horizon]
        signal = rule.exit_signal(view) if view else None
        if signal:
            return EXIT_SIGNAL, signal
        return None, ""

    def _buys(  # noqa: PLR0913, PLR0917 - the check's whole state
        self,
        now: datetime,
        today: date,
        quotes: dict[str, Quote],
        listings: dict[str, Listing],
        market_up: bool,
        kill: bool,
        stale: bool,
    ) -> tuple[int, int]:
        trades = [t for t in self.trades() if t.is_open]
        seen_today = {
            (e.body["symbol"], e.body["horizon"])
            for e in self._store.agent_events(SIGNAL_BUY_EVENT)
            if e.at.astimezone(TZ).date() == today
        }
        market = Market(self._config.capital, frozenset(listings), kill, stale)
        opened = refused = 0
        for symbol, quote in sorted(quotes.items()):
            view = self._view(symbol, quote.price, market_up)
            if view is None or symbol not in listings:
                continue
            for rule in RULES:
                setup = rule.setup(view)
                if setup is None or (symbol, rule.horizon) in seen_today:
                    continue
                listing = listings[symbol]
                order = Order(symbol, listing.industry, rule.horizon, quote.price, setup.stop)
                verdict = check(order, market, trades)
                shares = verdict.shares
                body = {
                    "tradeId": trade_id(symbol, rule.horizon, now),
                    "symbol": symbol,
                    "industry": listing.industry,
                    "horizon": rule.horizon,
                    "price": quote.price,
                    "stop": round(setup.stop, 2),
                    "target": round(setup.target, 2),
                    "reasons": list(setup.reasons),
                    "taken": verdict.allowed,
                    "refused": verdict.refused,
                    "shares": shares,
                    "costs": round(order_costs(quote.price * shares, buy=True), 2) if shares else 0,
                }
                event = AgentEvent(now, SIGNAL_BUY_EVENT, body)
                self._store.append_agent_event(event)
                seen_today.add((symbol, rule.horizon))
                if verdict.allowed:
                    trades.append(trade_from(event))
                    opened += 1
                else:
                    refused += 1
        return opened, refused

    # ------------------------------------------------------------------ the report

    def report(self) -> dict[str, Any]:
        """What the API serves: the last check, open and closed trades, today's buy
        recommendations, and accuracy per horizon."""
        checks = self._store.agent_events(SIGNAL_CHECK_EVENT)
        trades = self.trades()
        today = self._clock().astimezone(TZ).date()
        buys = [
            e.body | {"at": e.at.isoformat()}
            for e in self._store.agent_events(SIGNAL_BUY_EVENT)
            if e.at.astimezone(TZ).date() == today
        ]
        open_trades = [t for t in trades if t.is_open]
        closed = sorted(
            (t for t in trades if not t.is_open), key=lambda t: t.closed_at or t.opened_at
        )[-SIGNALS_RECENT_CLOSED:]
        return {
            "lastCheck": (checks[-1].body | {"at": checks[-1].at.isoformat()} if checks else None),
            "horizons": HORIZON_LABELS,
            "open": [self._row(t) for t in open_trades],
            "closed": [self._row(t) for t in reversed(closed)],
            "buysToday": buys,
            "accuracy": accuracy(trades),
        }

    def _row(self, t: Trade) -> dict[str, Any]:
        quote = self._last_quotes.get(t.symbol)
        last = t.exit_price if t.exit_price is not None else (quote.price if quote else None)
        return {
            "tradeId": t.trade_id,
            "symbol": t.symbol,
            "horizon": t.horizon,
            "openedAt": t.opened_at.isoformat(),
            "entry": t.entry,
            "shares": t.shares,
            "stop": t.stop,
            "target": t.target,
            "reasons": list(t.reasons),
            "last": last,
            "profitRupees": round(t.profit(last), 2) if last is not None else None,
            "closedAt": t.closed_at.isoformat() if t.closed_at else None,
            "exitReason": t.exit_reason,
        }
