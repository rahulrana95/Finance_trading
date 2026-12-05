"""Index lists are fetched once a week and an old list is kept when NSE fails."""

from datetime import UTC, datetime, timedelta

from steady.adapters.memory import MemoryStore
from steady.constants import INDEX_FILES
from steady.domain import IndexList, IndexMember
from steady.services.indices import IndexService
from tests.support import FakeIndices

NOW = datetime(2026, 12, 5, 10, 0, tzinfo=UTC)
INFY = IndexMember("INFY", "Infosys Ltd.", "Information Technology", "INE009A01021")


def test_fetches_every_index_once_and_keeps_them_for_a_week():
    store, source = MemoryStore(), FakeIndices({"niftyit": [INFY]})
    clock = [NOW]
    service = IndexService(source, store, lambda: clock[0])
    lists = service.lists()
    assert [i.name for i in lists] == [name for name, _, _ in INDEX_FILES]
    assert lists[0].group == "Broad"
    assert next(i for i in lists if i.name == "Nifty IT").members == (INFY,)
    assert len(source.calls) == len(INDEX_FILES)
    clock[0] = NOW + timedelta(days=6)
    service.lists()
    assert len(source.calls) == len(INDEX_FILES)  # still fresh
    clock[0] = NOW + timedelta(days=7)
    assert service.lists()[0].fetched_at == NOW + timedelta(days=7)
    assert len(source.calls) == 2 * len(INDEX_FILES)


def test_keeps_the_old_list_when_a_refresh_fails_and_skips_a_list_never_fetched():
    store = MemoryStore()
    old = IndexList("Nifty 50", "Broad", (INFY,), NOW - timedelta(days=30))
    store.save_index(old)
    failing: dict[str, list[IndexMember] | None] = {key: None for _, key, _ in INDEX_FILES}
    lists = IndexService(FakeIndices(failing), store, lambda: NOW).lists()
    assert lists == [old]
