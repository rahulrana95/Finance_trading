from pydantic import SecretStr

from koshava.config import MIN_SECRET_CHARS, REPO_ROOT, Settings


def test_reads_prefixed_environment(monkeypatch):
    monkeypatch.setenv("KOSHAVA_GOOGLE_CLIENT_ID", "abc")
    monkeypatch.setenv("KOSHAVA_ALLOWED_EMAILS", " A@x.com ,b@y.com,, ")
    monkeypatch.setenv("KOSHAVA_SESSION_SECRET", "k" * MIN_SECRET_CHARS)
    s = Settings()
    assert s.google_client_id == "abc"
    assert s.allowed() == frozenset({"a@x.com", "b@y.com"})
    assert s.secret() == b"k" * MIN_SECRET_CHARS


def test_defaults_fail_closed(monkeypatch):
    for name in ("GOOGLE_CLIENT_ID", "ALLOWED_EMAILS", "SESSION_SECRET"):
        monkeypatch.delenv(f"KOSHAVA_{name}", raising=False)
    s = Settings()
    assert s.allowed() == frozenset()
    assert s.secret() is None
    assert s.cookie_secure is True
    assert s.static_dir is None
    assert s.strategies_dir == REPO_ROOT / "strategies"


def test_secret_one_char_short_is_refused():
    assert Settings(session_secret=SecretStr("k" * (MIN_SECRET_CHARS - 1))).secret() is None


def test_repo_root_holds_the_strategies_folder():
    assert (REPO_ROOT / "strategies").is_dir()
    assert (REPO_ROOT / "AGENTS.md").is_file()
