"""Company logos, fetched once by the server and kept; a miss is tried again a week later."""

from datetime import timedelta

from steady.clock import Clock
from steady.constants import LOGO_MAX_AGE_DAYS, LOGO_RETRY_DAYS
from steady.domain import Logo
from steady.ports import LogoSource, LogoSourceError, Store

NO_IMAGE = ""


class LogoService:
    def __init__(self, source: LogoSource, store: Store, clock: Clock) -> None:
        self._source, self._store, self._clock = source, store, clock

    def logo(self, symbol: str) -> Logo | None:
        """The stored logo while fresh, else fetched again; a failed fetch keeps the old one."""
        now = self._clock()
        old = self._store.stored_logo(symbol)
        if old:
            keep = LOGO_MAX_AGE_DAYS if old.image else LOGO_RETRY_DAYS
            if now - old.fetched_at < timedelta(days=keep):
                return old
        try:
            site = self._source.website(symbol)
            found = self._source.icon(site) if site else None
        except LogoSourceError:
            return old
        fresh = Logo(site, found[0] if found else None, found[1] if found else NO_IMAGE, now)
        self._store.save_logo(symbol, fresh)
        return fresh
