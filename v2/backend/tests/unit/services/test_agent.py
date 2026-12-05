"""The options paper agent: fetching days, replaying, the journal and the kill switch."""

from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Any
from zoneinfo import ZoneInfo

import pytest
from fintrade.core.bars import DailyContractBar

from steady.adapters.memory import MemoryStore
from steady.constants import KILL_SWITCH_EVENT, RUN_EVENT
from steady.domain import AgentEvent, OptionDay
from steady.services.agent import AgentService, digest, weekdays
from tests.chain import chain, without_lot
from tests.support import FakeOptionDays

IST = ZoneInfo("Asia/Kolkata")
START = date(2026, 12, 7)
EXPIRIES = (date(2026, 12, 15), date(2026, 12, 22), date(2026, 12, 29))


def at(day: date, hour: int = 20, minute: int = 0) -> datetime:
    return datetime(day.year, day.month, day.day, hour, minute, tzinfo=IST)


def bars_for(day: date, forward: float = 25_000.0) -> list[DailyContractBar]:
    return [b for e in EXPIRIES if e > day for b in chain(day, e, forward, vol=0.13)]


class Clock:
    def __init__(self, now: datetime) -> None:
        self.now = now

    def __call__(self) -> datetime:
        return self.now


def service(data: dict[date, Any], now: datetime, capital: int = 500_000):
    clock = Clock(now)
    store = MemoryStore()
    source = FakeOptionDays(data, clock)
    return AgentService(source, store, clock, Decimal(capital), START), store, source, clock


def two_weeks() -> dict[date, Any]:
    forwards = dict.fromkeys(weekdays(START, date(2026, 12, 18)), 25_000.0)
    forwards[date(2026, 12, 16)] = 24_600.0  # a fall: some put spreads are stopped out
    return {day: bars_for(day, f) for day, f in forwards.items()}


@pytest.fixture(scope="module")
def ran():
    agent, store, source, clock = service(two_weeks(), at(date(2026, 12, 18)))
    agent.cycle()
    return agent, store, source, clock


def test_a_run_trades_through_two_weeks_and_reports_everything(ran):
    agent, store, _, _ = ran
    body = agent.latest()
    assert body is not None
    assert (body["status"], body["asOf"], body["startDay"]) == (
        "running",
        "2026-12-18",
        "2026-12-07",
    )
    assert body["killSwitch"] is False
    account = body["account"]
    assert account["capital"] == "500000.00"
    assert account["trades"] == len(body["closed"]) > 0
    assert len(account["daily"]) == 10
    assert {d["kind"] for d in body["decisions"]} >= {"opened"}
    assert body["decisions"][0]["day"] == "2026-12-18"  # newest first
    opened = next(d for d in body["decisions"] if d["kind"] == "opened")
    assert opened["chosen"]["parts"]
    assert len(opened["candidates"]) <= 9
    closed = body["closed"][0]
    assert closed["conviction"] is not None
    assert closed["reasons"]
    assert body["market"]["expiry"] == "2026-12-29"
    assert body["data"]["daysStored"] == 10
    assert body["data"]["error"] == ""
    for trade in body["open"]:
        assert trade["legs"][0]["side"] == "buy"  # hedge first
        assert Decimal(trade["stopAt"]) > Decimal(trade["credit"]) > Decimal(trade["targetAt"])
    assert len(store.agent_events(RUN_EVENT)) == 1


def test_an_unchanged_run_is_not_journaled_again(ran):
    agent, store, source, clock = ran
    clock.now += timedelta(hours=1)
    calls = len(source.calls)
    agent.cycle()
    assert len(source.calls) == calls  # every day is stored already
    assert len(store.agent_events(RUN_EVENT)) == 1


def test_before_any_trading_day_the_agent_waits():
    agent, _store, source, _ = service({}, at(START, 10))
    assert agent.latest() is None
    agent.cycle()
    body = agent.latest()
    assert body is not None
    assert body["status"] == "waiting"
    assert source.calls == []  # today's file is not out before the evening
    assert body["data"] == {
        "source": "NSE F&O daily file (nsearchives)",
        "daysStored": 0,
        "holidays": [],
        "lastDay": None,
        "fetchedAt": None,
        "error": "",
    }


def test_a_recent_missing_file_is_tried_again_but_an_old_one_is_a_holiday():
    tuesday = date(2026, 12, 8)
    agent, store, _source, clock = service({START: bars_for(START)}, at(tuesday))
    agent.cycle()
    assert [d.day for d in store.stored_option_days()] == [START]  # Tuesday: maybe not posted
    clock.now = at(date(2026, 12, 10), 10)
    agent.cycle()
    days = store.stored_option_days()
    assert [(d.day, d.holiday) for d in days] == [(START, False), (tuesday, True)]
    assert agent.latest()["data"]["holidays"] == ["2026-12-08"]


def test_a_failed_download_stops_the_fetch_and_is_reported():
    data = {START: bars_for(START), date(2026, 12, 8): "down"}
    agent, _store, source, _ = service(data, at(date(2026, 12, 9)))
    agent.cycle()
    assert date(2026, 12, 9) not in source.calls
    body = agent.latest()
    assert body["data"]["error"] == "No NSE F&O file for 2026-12-08: down"
    assert body["status"] == "running"


def test_the_kill_switch_is_journaled_and_applies_from_that_day_close():
    data = {d: bars_for(d) for d in weekdays(START, date(2026, 12, 9))}
    agent, store, _, clock = service(data, at(date(2026, 12, 8), 12))
    assert agent.kill_switch_on() is False
    agent.set_kill_switch(True)
    assert agent.kill_switch_on() is True
    clock.now = at(date(2026, 12, 9))
    agent.cycle()
    reasons = {d["day"]: d["reason"] for d in agent.latest()["decisions"]}
    assert reasons["2026-12-08"] == "kill switch on: no new trades"
    assert reasons["2026-12-09"] == "kill switch on: no new trades"
    assert reasons["2026-12-07"].startswith("chose conviction")
    agent.set_kill_switch(False)
    assert agent.latest()["killSwitch"] is False
    assert [e.body["on"] for e in store.agent_events(KILL_SWITCH_EVENT)] == [True, False]


def test_lot_sizes_are_the_most_common_per_expiry():
    day = AgentService._lot_sizes
    bars = chain(START, EXPIRIES[0], width=100) + without_lot(chain(START, EXPIRIES[1], width=100))
    found = day([OptionDay(START, tuple(bars), False, at(START))])
    assert found == {EXPIRIES[0]: 65}


def test_weekdays_and_the_digest_ignore_weekends_and_run_time():
    assert weekdays(date(2026, 12, 11), date(2026, 12, 14)) == [
        date(2026, 12, 11),
        date(2026, 12, 14),
    ]
    assert digest({"ranAt": "a", "x": 1}) == digest({"ranAt": "b", "x": 1})
    assert digest({"x": 1}) != digest({"x": 2})


def test_journal_events_are_kept_in_order():
    store = MemoryStore()
    store.append_agent_event(AgentEvent(at(START), RUN_EVENT, {"n": 1}))
    assert store.agent_events(RUN_EVENT)[0].body == {"n": 1}
