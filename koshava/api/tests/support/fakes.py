"""Shared fakes and builders. Only the outer boundaries (Google, the strategy code) are faked."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from pydantic import SecretStr

from koshava.algos import Algo
from koshava.app import create_app
from koshava.config import Settings
from koshava.constants import CSRF_HEADER
from koshava.google_auth import AuthError

SECRET = "s" * 40
CLIENT_ID = "client-123.apps.googleusercontent.com"
OWNER = "owner@example.com"
T0 = datetime(2026, 12, 22, 9, 50, tzinfo=UTC)  # 15:20 IST, a Tuesday
CSRF = {CSRF_HEADER: "1"}


class Clock:
    """A clock the test moves by hand."""

    def __init__(self, now: datetime = T0) -> None:
        self.now = now

    def __call__(self) -> datetime:
        return self.now

    def advance(self, delta: timedelta) -> None:
        self.now += delta


class FakeVerifier:
    """Accepts 'good:<email>' and rejects anything else."""

    def verify(self, credential: str) -> str:
        if credential.startswith("good:"):
            return credential.removeprefix("good:")
        raise AuthError("token rejected: InvalidSignatureError")


@dataclass
class FakeSignals:
    """Stands in for strategies/*/signal.py and the Yahoo download."""

    answers: dict[str, dict[str, Any]] = field(default_factory=dict)
    fail: set[str] = field(default_factory=set)
    refresh_fails: bool = False
    refreshes: int = 0
    calls: list[str] = field(default_factory=list)

    def refresh(self) -> None:
        self.refreshes += 1
        if self.refresh_fails:
            raise OSError("network down")

    def decide(self, algo: Algo, now: datetime) -> dict[str, Any]:
        self.calls.append(algo.id)
        if algo.id in self.fail:
            raise RuntimeError("boom")
        return self.answers.get(algo.id, no_entry())


def no_entry(**extra: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "day": "2026-12-22",
        "close": 25313.25,
        "action": "NO ENTRY",
        "reasons": ["no up signal today"],
        "watch": ["MACD: a close above about 27,523 turns the bar green"],
        "expiry": "2026-12-29",
        "days_to_expiry": 7,
        "short": 25050,
        "hedge": 24850,
    }
    return {**base, **extra}


def enter(**extra: Any) -> dict[str, Any]:
    values: dict[str, Any] = {
        "action": "ENTER (bull put spread)",
        "reasons": ["EMA 9 crossed above EMA 21"],
    }
    return no_entry(**{**values, **extra})


def settings(tmp: Path | None = None, **extra: Any) -> Settings:
    values: dict[str, Any] = {
        "google_client_id": CLIENT_ID,
        "allowed_emails": f"{OWNER}, Second@Example.com",
        "session_secret": SecretStr(SECRET),
        "cookie_secure": False,
    }
    if tmp is not None:
        values["strategies_dir"] = tmp
    values.update(extra)
    return Settings(**values)


def write_results(strategies: Path, folder: str, avg: float = 21.78) -> None:
    (strategies / folder).mkdir(parents=True, exist_ok=True)
    body = {"summary": {"avgRoiPct": avg, "trades": 54}, "trades": []}
    (strategies / folder / "results.json").write_text(json.dumps(body))


def client(
    cfg: Settings,
    signals: FakeSignals | None = None,
    clock: Clock | None = None,
) -> TestClient:
    app = create_app(
        cfg,
        verifier=FakeVerifier(),
        signals=signals or FakeSignals(),
        clock=clock or Clock(),
        warm=False,
    )
    return TestClient(app)


def signed_in(c: TestClient, email: str = OWNER) -> TestClient:
    r = c.post("/api/auth/google", json={"credential": f"good:{email}"}, headers=CSRF)
    assert r.status_code == 200, r.text
    return c


def rsa_key() -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)
