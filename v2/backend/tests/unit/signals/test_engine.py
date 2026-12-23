"""The 5-minute check: buys through the pre-trade check, exits, and the report."""

from datetime import UTC, date, datetime, timedelta

import pytest

from steady.adapters.memory import MemoryStore
from steady.domain import AgentEvent, Listing
from steady.signals.book import trade_id
from steady.signals.engine import (
    EngineConfig,
    SignalEngine,
    in_market_hours,
    trading_days_between,
)
from tests.support import FakeCandles, FakeQuotes, trend_bars

TUE = datetime(2026, 11, 17, 5, 0, tzinfo=UTC)  # 10:30 India time
UNIVERSE = (
    Listing("AAA", "Aaa", "Tech"),
    Listing("BBB", "Bbb", "Tech"),
    Listing("CCC", "Ccc", "Tech"),
    Listing("DDD", "Ddd", "Bank"),
    Listing("EEE", "Eee", "Bank"),
)
BARS = trend_bars()
BREAKOUT = BARS[-1].close + 2


class Clock:
    def __init__(self, now: datetime) -> None:
        self.now = now

    def __call__(self) -> datetime:
        return self.now


class Switch:
    on = False

    def __call__(self) -> bool:
        return self.on


def build(prices: dict[str, float] | None = None, *, nifty: bool = True, feed: bool = True):
    clock, switch, store = Clock(TUE), Switch(), MemoryStore()
    data = {s.symbol: BARS for s in UNIVERSE} | {"EEE": None}
    data["^NSEI"] = BARS if nifty else None
    quotes = FakeQuotes(clock, prices if prices is not None else {}) if feed else None
    engine = SignalEngine(
        quotes, FakeCandles(data), store, clock, EngineConfig(2_000_000.0, UNIVERSE, switch)
    )
    return engine, clock, switch, store, quotes


def kinds(store: MemoryStore, kind: str) -> list[AgentEvent]:
    return store.agent_events(kind)


def test_market_hours_and_trading_days():
    india = TUE.astimezone(__import__("zoneinfo").ZoneInfo("Asia/Kolkata"))
    assert in_market_hours(india)
    assert not in_market_hours(india.replace(hour=9, minute=0))
    assert not in_market_hours(india.replace(hour=15, minute=31))
    assert not in_market_hours(india + timedelta(days=4))  # Saturday
    assert trading_days_between(date(2026, 11, 20), date(2026, 11, 23)) == 1  # Fri to Mon
    assert trading_days_between(date(2026, 11, 17), date(2026, 11, 17)) == 0


def test_outside_market_hours_nothing_happens():
    engine, clock, *_, store, _ = build({"AAA": BREAKOUT})
    clock.now = TUE.replace(hour=12)  # 17:30 India time
    assert engine.tick() == {"status": "Market closed"}
    assert store.agent_events("signal_check") == []


def test_without_a_feed_or_with_a_failing_feed_the_check_is_logged_and_nothing_trades():
    engine, *_, store, _ = build(feed=False)
    assert engine.tick()["status"].startswith("No live price feed")
    engine, *_, store2, quotes = build({"AAA": BREAKOUT})
    quotes.error = "Dhan refused the price request (HTTP 401)"
    assert engine.tick() == {"status": "Dhan refused the price request (HTTP 401)"}
    assert len(kinds(store, "signal_check")) == len(kinds(store2, "signal_check")) == 1
    assert kinds(store2, "signal_buy") == []


def test_buys_pass_the_check_in_order_and_refusals_are_logged():
    prices = {"AAA": BREAKOUT, "BBB": BREAKOUT, "CCC": BREAKOUT, "DDD": BREAKOUT, "ZZZ": 1.0}
    engine, _, _, store, _ = build(prices)
    result = engine.tick()
    assert (result["status"], result["quotes"], result["marketUp"]) == ("ok", 5, True)
    buys = kinds(store, "signal_buy")
    taken = [(b.body["symbol"], b.body["horizon"]) for b in buys if b.body["taken"]]
    refused = {
        (b.body["symbol"], b.body["horizon"]): b.body["refused"]
        for b in buys
        if not b.body["taken"]
    }
    assert taken == [("AAA", "short"), ("BBB", "short"), ("DDD", "short")]
    assert refused[("AAA", "long")] == "Would exceed 5% of capital in one stock"
    assert refused[("CCC", "short")] == "Already 2 stocks in this industry"
    assert (result["opened"], result["refused"]) == (3, len(refused))
    first = buys[0].body
    assert first["shares"] * first["price"] <= 100_000
    assert first["costs"] > 0
    # a second check the same day repeats nothing and closes nothing (no same-day exits)
    engine._quotes.prices = {"AAA": 1.0}  # far below the stop
    again = engine.tick()
    assert (again["opened"], again["refused"], again["closed"]) == (0, 0, 0)
    assert len(kinds(store, "signal_buy")) == len(buys)


def test_exits_by_stop_target_and_time_from_the_next_day():
    engine, clock, _, store, quotes = build({"AAA": BREAKOUT, "BBB": BREAKOUT, "DDD": BREAKOUT})
    engine.tick()
    clock.now = TUE + timedelta(days=1)
    quotes.prices = {"AAA": 150.0, "BBB": 300.0, "DDD": BREAKOUT - 1}
    assert engine.tick()["closed"] == 2
    reasons = {e.body["symbol"]: e.body["reason"] for e in kinds(store, "signal_exit")}
    assert reasons == {"AAA": "stop", "BBB": "target"}
    clock.now = datetime(2026, 11, 26, 5, 0, tzinfo=UTC)  # 7 trading days after the 17th
    assert engine.tick()["closed"] == 1
    last = kinds(store, "signal_exit")[-1].body
    assert (last["symbol"], last["reason"]) == ("DDD", "time")
    assert last["detail"] == "Held 7 trading days, the limit for this horizon"


def manual_buy(store: MemoryStore, symbol: str, at: datetime) -> None:
    body = {
        "tradeId": trade_id(symbol, "short", at),
        "symbol": symbol,
        "industry": "Bank",
        "horizon": "short",
        "price": 200.0,
        "stop": 1.0,
        "target": 1000.0,
        "reasons": ["manual"],
        "taken": True,
        "refused": None,
        "shares": 10,
        "costs": 1.0,
    }
    store.append_agent_event(AgentEvent(at, "signal_buy", body))


def test_exit_signal_and_stocks_without_bars_or_quotes():
    engine, _, _, store, _ = build({"DDD": BARS[-1].close - 10, "EEE": 500.0})
    manual_buy(store, "DDD", TUE - timedelta(days=1))
    manual_buy(store, "EEE", TUE - timedelta(days=1))  # no daily bars: no exit signal possible
    manual_buy(store, "BBB", TUE - timedelta(days=1))  # no quote: untouched
    assert engine.tick()["closed"] == 1
    exit_ = kinds(store, "signal_exit")[0].body
    assert (exit_["symbol"], exit_["reason"]) == ("DDD", "signal")
    assert exit_["detail"] == "Fell below its 20-day average"


def test_stale_prices_kill_switch_and_no_market_trend_block_new_buys():
    engine, _, switch, store, quotes = build({"AAA": BREAKOUT})
    quotes.age = timedelta(minutes=10)
    assert engine.tick()["status"] == "Prices older than 5 minutes: no new trades"
    assert not any(b.body["taken"] for b in kinds(store, "signal_buy"))
    engine, _, switch, store, quotes = build({"AAA": BREAKOUT})
    switch.on = True
    assert engine.tick()["status"] == "Kill switch on: no new trades"
    engine, *_ = build({}, nifty=False)
    result = engine.tick()
    assert (result["status"], result["marketUp"]) == (
        "Prices older than 5 minutes: no new trades",
        False,
    )


def test_report_shows_checks_trades_recommendations_and_accuracy():
    engine, clock, _, store, quotes = build({"AAA": BREAKOUT, "DDD": BREAKOUT})
    empty = engine.report()
    assert (empty["lastCheck"], empty["open"], empty["buysToday"]) == (None, [], [])
    engine.tick()
    manual_buy(store, "EEE", TUE - timedelta(days=1))
    clock.now = TUE + timedelta(days=1)
    quotes.prices = {"AAA": 300.0, "DDD": BREAKOUT + 0.5}
    engine.tick()
    report = engine.report()
    assert report["lastCheck"]["status"] == "ok"
    assert report["horizons"]["short"] == "Short term (1 to 7 trading days)"
    open_rows = {r["symbol"]: r for r in report["open"]}
    assert open_rows["DDD"]["last"] == BREAKOUT + 0.5
    assert open_rows["DDD"]["profitRupees"] is not None
    assert open_rows["EEE"]["last"] is None
    assert open_rows["EEE"]["profitRupees"] is None
    (closed,) = report["closed"]
    assert (closed["symbol"], closed["exitReason"], closed["last"]) == ("AAA", "target", 300.0)
    assert closed["closedAt"] is not None
    # only today's recommendations (yesterday's AAA/DDD short buys are not listed)
    assert report["buysToday"]
    assert all(b["at"].startswith("2026-11-18") for b in report["buysToday"])
    assert report["accuracy"]["short"]["closed"] == 1
    assert report["accuracy"]["short"]["winRatePct"] == pytest.approx(100.0)
