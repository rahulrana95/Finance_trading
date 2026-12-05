"""Saved prices and results: reuse when nothing can have changed, fetch only what is new."""

from datetime import UTC, date, datetime, timedelta

from steady.adapters.memory import MemoryStore
from steady.domain import Close, StoredPrices
from steady.services.cache import CachedFundamentals, CachedPrices, join
from tests.support import FakeFundamentals, FakePrices, closes, results

FRIDAY_EVENING = datetime(2026, 12, 4, 13, 0, tzinfo=UTC)  # 18:30 India time
HISTORY = closes([100.0 + i for i in range(30)], end=date(2026, 12, 4))


def test_join_keeps_saved_days_and_takes_fresh_ones_from_their_first_day():
    saved = tuple(HISTORY[:20])
    fresh = [Close(c.day, c.close + 1) for c in HISTORY[15:]]
    joined = join(saved, fresh)
    assert len(joined) == 30
    assert joined[14] == HISTORY[14]
    assert joined[15].close == HISTORY[15].close + 1
    assert join(saved, []) == saved


def test_first_time_fetches_everything_and_saves_it():
    source, store = FakePrices(default=HISTORY), MemoryStore()
    cached = CachedPrices(source, store, lambda: FRIDAY_EVENING)
    assert (cached.name, cached.official) == ("Fake prices", False)
    assert cached.daily_closes("TITAN") == HISTORY
    assert source.since == [None]
    assert store.stored_prices("TITAN") == StoredPrices(tuple(HISTORY), FRIDAY_EVENING)


def test_saved_after_the_close_is_reused_without_fetching():
    source, store = FakePrices(default=HISTORY), MemoryStore()
    store.save_prices("TITAN", StoredPrices(tuple(HISTORY), FRIDAY_EVENING - timedelta(hours=2)))
    assert CachedPrices(source, store, lambda: FRIDAY_EVENING).daily_closes("TITAN") == HISTORY
    assert source.calls == []


def test_saved_before_the_close_fetches_only_the_last_days():
    store = MemoryStore()
    store.save_prices(
        "TITAN", StoredPrices(tuple(HISTORY[:-1]), datetime(2026, 12, 3, 13, 0, tzinfo=UTC))
    )
    source = FakePrices(default=HISTORY)
    got = CachedPrices(source, store, lambda: FRIDAY_EVENING).daily_closes("TITAN")
    assert got == HISTORY
    assert source.since == [date(2026, 11, 23)]  # the last saved day less 10 days
    assert store.stored_prices("TITAN").fetched_at == FRIDAY_EVENING  # type: ignore[union-attr]


def test_an_empty_saved_history_is_fetched_again():
    store = MemoryStore()
    store.save_prices("TITAN", StoredPrices((), FRIDAY_EVENING))
    source = FakePrices(default=HISTORY)
    assert CachedPrices(source, store, lambda: FRIDAY_EVENING).daily_closes("TITAN") == HISTORY
    assert source.since == [None]


def test_results_are_reused_for_a_week():
    store, books = MemoryStore(), results()
    source = FakeFundamentals(default=books)
    week_later = FRIDAY_EVENING + timedelta(days=8)
    assert CachedFundamentals(source, store, lambda: FRIDAY_EVENING).financials("TITAN") == books
    assert (
        CachedFundamentals(source, store, lambda: FRIDAY_EVENING + timedelta(days=6)).financials(
            "TITAN"
        )
        == books
    )
    assert source.calls == ["TITAN"]
    CachedFundamentals(source, store, lambda: week_later).financials("TITAN")
    assert source.calls == ["TITAN", "TITAN"]
    assert store.stored_financials("TITAN") == (books, week_later)
