"""Both stores (memory and database) must behave the same."""

from datetime import UTC, date, datetime, timedelta

import pytest
from sqlalchemy.orm import Session

from steady.adapters.memory import MemoryStore
from steady.core.quality import Quality
from steady.core.screen import Chance, Odds, Recovery
from steady.core.why import Drop, FallWhy
from steady.db.codec import to_index
from steady.db.engine import make_engine
from steady.db.models import Base, FundamentalsRecord, PriceHistory, ScreenRecord
from steady.db.store import SqlStore
from steady.domain import (
    AgentEvent,
    ChartSnapshot,
    Close,
    Evidence,
    IndexList,
    IndexMember,
    Logo,
    MarketPoint,
    OptionDay,
    Screen,
    ScreenRow,
    Signal,
    StoredPrices,
)
from steady.ports import Store
from tests.chain import chain
from tests.support import results

NOW = datetime(2026, 11, 17, 10, 0, tzinfo=UTC)


def sql_store() -> SqlStore:
    engine = make_engine("sqlite://")
    Base.metadata.create_all(engine)
    return SqlStore(engine)


@pytest.fixture(params=[MemoryStore, sql_store], ids=["memory", "database"])
def make(request: pytest.FixtureRequest):
    made: list[Store] = []

    def build() -> Store:
        made.append(request.param())
        return made[-1]

    yield build
    for store in made:
        store.close()


def test_the_latest_screen_is_kept_whole(make):
    store: Store = make()
    assert store.latest_screen() is None
    why = (Evidence("The whole market is in a fall", True, "Nifty is 16% below."),)
    back = (Recovery(3, 2, 1, 4.5, 4.5, 4.5, 50.0, 2),)
    cell = (Chance(20.0, 12, 1, 2, 50.0, 9.5, 90.5),)
    odds = (Odds(25.0, "deep", True, 3, 2, 50.0, 50.0, cell, back),)
    rows = (
        ScreenRow(
            "TITAN",
            "Titan",
            "Jewels",
            75.0,
            "2026-11-17",
            100.0,
            25.0,
            25.0,
            2,
            1,
            2,
            back,
            6.5,
            Quality(True, "FY2023-FY2026", 12.0, None, ("x",)),
            "high",
            why,
            1_000_000.0,
            "large",
            50_000.0,
            700.0,
            FallWhy(
                "2026-01-02",
                100.0,
                -3.0,
                -20.0,
                4,
                "2026-09-30",
                -5.0,
                -40.0,
                (Drop("2026-02-01", -12.0, 4.5), Drop("2026-03-01", -6.0, None)),
                "earnings",
            ),
        ),
    )
    signals = (
        Signal(
            "TITAN",
            "Titan",
            "2020-03-23",
            900.0,
            31.0,
            38.0,
            True,
            (5.0, 30.0, None, None),
            None,
            None,
        ),
    )
    series = (MarketPoint("2026-12-04", 26000.0, 2.4),)
    first = Screen("s1", NOW, 500, 447, 16.0, "deep", odds, rows, signals, series)
    second = Screen("s2", NOW + timedelta(days=1), 500, 440, 3.0, "fine", (), (), (), ())
    store.save_screen(first)
    assert store.latest_screen() == first
    store.save_screen(second)
    assert store.latest_screen() == second


def test_a_screen_stored_by_an_older_version_is_ignored():
    store = sql_store()
    with Session(store._engine) as session, session.begin():
        session.add(ScreenRecord(id="old", created_at=NOW, body={"market_down": True, "rows": []}))
    assert store.latest_screen() is None
    store.close()


def test_prices_and_results_are_saved_and_replaced(make):
    store: Store = make()
    assert store.stored_prices("TITAN") is None
    assert store.stored_financials("TITAN") is None
    prices = StoredPrices(
        (Close(date(2026, 12, 3), 101.5, 1000.0), Close(date(2026, 12, 4), 99.0, 0.0)), NOW
    )
    store.save_prices("TITAN", prices)
    assert store.stored_prices("TITAN") == prices
    later = StoredPrices(prices.closes[:1], NOW + timedelta(days=1))
    store.save_prices("TITAN", later)
    assert store.stored_prices("TITAN") == later
    books = results(cash_flow=(None, 1.0, 2.0, 3.0), debt=None)
    store.save_financials("TITAN", books, NOW)
    assert store.stored_financials("TITAN") == (books, NOW)


def test_prices_and_results_saved_by_an_older_version_are_fetched_again():
    store = sql_store()
    with Session(store._engine) as session, session.begin():
        session.add(PriceHistory(symbol="OLD", fetched_at=NOW, closes=[["2026-12-04", 99.0]]))
        session.add(FundamentalsRecord(symbol="OLD", fetched_at=NOW, body={"years": ["2026"]}))
    assert store.stored_prices("OLD") is None
    assert store.stored_financials("OLD") is None
    store.close()


def test_index_lists_are_saved_and_replaced(make):
    store = make()
    assert store.stored_indices() == []
    first = IndexList(
        "Nifty IT", "Sector", (IndexMember("INFY", "Infosys Ltd.", "IT", "INE009A01021"),), NOW
    )
    store.save_index(first)
    later = IndexList("Nifty IT", "Sector", (), NOW + timedelta(days=7))
    store.save_index(later)
    store.save_index(IndexList("Nifty 50", "Broad", first.members, NOW))
    assert sorted(store.stored_indices(), key=lambda i: i.name) == [
        IndexList("Nifty 50", "Broad", first.members, NOW),
        later,
    ]


def test_logos_are_saved_and_replaced_including_a_miss(make):
    store = make()
    assert store.stored_logo("KPITTECH") is None
    store.save_logo("KPITTECH", Logo(None, None, "", NOW))
    found = Logo("https://www.kpit.com", b"\x89PNG", "image/png", NOW + timedelta(days=7))
    store.save_logo("KPITTECH", found)
    assert store.stored_logo("KPITTECH") == found


def test_fno_lots_are_kept_and_old_four_field_members_still_load(make):
    store = make()
    fno = IndexList(
        "F&O stocks", "Derivatives", (IndexMember("INFY", "INFOSYS", "", "", 400),), NOW
    )
    store.save_index(fno)
    assert store.stored_indices() == [fno]


def test_members_saved_before_lot_sizes_load_with_no_lot():
    assert to_index("Nifty IT", "Sector", NOW, [["INFY", "Infosys", "IT", "INE0"]]) == IndexList(
        "Nifty IT", "Sector", (IndexMember("INFY", "Infosys", "IT", "INE0", None),), NOW
    )


def test_option_days_are_saved_replaced_and_kept_in_order(make):
    store: Store = make()
    assert store.stored_option_days() == []
    later, earlier = date(2026, 12, 8), date(2026, 12, 7)
    bars = tuple(chain(earlier, date(2026, 12, 15), width=100))
    store.save_option_day(OptionDay(later, (), True, NOW))
    store.save_option_day(OptionDay(earlier, (), True, NOW))
    store.save_option_day(OptionDay(earlier, bars, False, NOW))
    found = store.stored_option_days()
    assert [d.day for d in found] == [earlier, later]
    assert found[0] == OptionDay(earlier, bars, False, NOW)
    assert found[1].holiday


def test_agent_events_are_appended_and_read_by_kind(make):
    store: Store = make()
    assert store.agent_events("run") == []
    first = AgentEvent(NOW, "run", {"n": 1, "nested": {"a": [1, "x"]}})
    switch = AgentEvent(NOW + timedelta(minutes=1), "kill_switch", {"on": True})
    second = AgentEvent(NOW + timedelta(minutes=2), "run", {"n": 2})
    for event in (first, switch, second):
        store.append_agent_event(event)
    assert store.agent_events("run") == [first, second]
    assert store.agent_events("kill_switch") == [switch]


def test_chart_snapshots_are_saved_listed_newest_first_and_deleted(make):
    store: Store = make()
    assert store.chart_snapshots() == []
    body = {"columns": ["close"], "periods": [{"start": 1, "end": 2, "rows": [[1.5]]}]}
    first = store.save_chart_snapshot(ChartSnapshot(None, NOW, "MACD up", "^NSEI", "1d", "n", body))
    second = store.save_chart_snapshot(ChartSnapshot(None, NOW, "b", "TITAN", "5m", "", body))
    assert first.id is not None
    assert second.id is not None
    assert first.id != second.id
    assert store.chart_snapshots() == [second, first]
    assert store.delete_chart_snapshot(first.id) is True
    assert store.delete_chart_snapshot(first.id) is False
    assert store.chart_snapshots() == [second]
