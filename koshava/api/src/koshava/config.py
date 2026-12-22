"""Settings, read from the environment (prefix KOSHAVA_). Secrets never have a usable default."""

from __future__ import annotations

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[4]
MIN_SECRET_CHARS = 32


class Settings(BaseSettings):
    """Everything the app reads from the environment."""

    model_config = SettingsConfigDict(env_prefix="KOSHAVA_", extra="ignore")

    google_client_id: str = ""
    allowed_emails: str = ""
    session_secret: SecretStr = SecretStr("")
    cookie_secure: bool = True
    static_dir: Path | None = None
    strategies_dir: Path = REPO_ROOT / "strategies"
    decision_ttl_seconds: int = 300

    def allowed(self) -> frozenset[str]:
        """The invited Google accounts, lower case. Empty means nobody can sign in."""
        return frozenset(e.strip().lower() for e in self.allowed_emails.split(",") if e.strip())

    def secret(self) -> bytes | None:
        """The session key, or None when it is missing or too short (sign-in then fails closed)."""
        raw = self.session_secret.get_secret_value()
        return raw.encode() if len(raw) >= MIN_SECRET_CHARS else None
