"""Logos are fetched once, kept 30 days (a miss: 7 days), and an old one survives a failure."""

from datetime import UTC, datetime, timedelta

from steady.adapters.memory import MemoryStore
from steady.domain import Logo
from steady.services.logos import LogoService
from tests.support import PNG, FakeLogos

NOW = datetime(2026, 12, 5, 10, 0, tzinfo=UTC)


def service(source: FakeLogos, store: MemoryStore, at: list[datetime]) -> LogoService:
    return LogoService(source, store, lambda: at[0])


def test_fetches_once_and_keeps_a_found_logo_for_30_days():
    source, store, at = FakeLogos(), MemoryStore(), [NOW]
    logos = service(source, store, at)
    assert logos.logo("KPITTECH") == Logo("https://www.kpittech.com", PNG, "image/png", NOW)
    at[0] = NOW + timedelta(days=29)
    logos.logo("KPITTECH")
    assert source.calls == ["KPITTECH"]
    at[0] = NOW + timedelta(days=30)
    assert logos.logo("KPITTECH").fetched_at == at[0]  # type: ignore[union-attr]
    assert source.calls == ["KPITTECH", "KPITTECH"]


def test_remembers_a_miss_for_a_week_with_or_without_a_website():
    source = FakeLogos({"NOSITE": None, "NOICON": "https://noicon.example"})
    store, at = MemoryStore(), [NOW]
    logos = service(source, store, at)
    assert logos.logo("NOSITE") == Logo(None, None, "", NOW)
    assert logos.logo("NOICON") == Logo("https://noicon.example", None, "", NOW)
    at[0] = NOW + timedelta(days=6)
    logos.logo("NOSITE")
    assert source.calls == ["NOSITE", "NOICON"]
    at[0] = NOW + timedelta(days=7)
    logos.logo("NOSITE")
    assert source.calls == ["NOSITE", "NOICON", "NOSITE"]


def test_a_failure_keeps_the_old_logo_and_saves_nothing():
    store = MemoryStore()
    old = Logo("https://www.titan.com", PNG, "image/png", NOW - timedelta(days=40))
    store.save_logo("TITAN", old)
    down = FakeLogos({"TITAN": "down", "NEW": "https://iconfail.example"})
    logos = service(down, store, [NOW])
    assert logos.logo("TITAN") == old
    assert logos.logo("NEW") is None
    assert store.stored_logo("NEW") is None
