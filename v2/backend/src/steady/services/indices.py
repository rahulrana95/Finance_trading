"""NSE index member lists: fetched weekly, kept in the store, old lists kept if a fetch fails."""

import logging
from datetime import timedelta
from threading import Lock

from steady.clock import Clock
from steady.constants import INDEX_FILES, INDEX_MAX_AGE_DAYS
from steady.domain import IndexList
from steady.ports import IndexSource, IndexSourceError, Store

log = logging.getLogger(__name__)


class IndexService:
    def __init__(self, source: IndexSource, store: Store, clock: Clock) -> None:
        self._source, self._store, self._clock = source, store, clock
        self._lock = Lock()

    def lists(self) -> list[IndexList]:
        """Every index in INDEX_FILES order, refreshing any that are missing or a week old."""
        with self._lock:
            now = self._clock()
            have = {i.name: i for i in self._store.stored_indices()}
            for name, key, group in INDEX_FILES:
                old = have.get(name)
                if old and now - old.fetched_at < timedelta(days=INDEX_MAX_AGE_DAYS):
                    continue
                try:
                    fresh = IndexList(name, group, tuple(self._source.members(key)), now)
                except IndexSourceError as error:
                    log.warning("index list %s not refreshed: %s", name, error)
                    continue
                self._store.save_index(fresh)
                have[name] = fresh
            return [have[name] for name, _, _ in INDEX_FILES if name in have]
