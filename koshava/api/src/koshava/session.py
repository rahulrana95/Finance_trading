"""Signed session cookie: SESSION_IDLE_DAYS from the last visit, renewed while it is used.

The cookie holds the email, when the session started and when it was last renewed, signed
with HMAC-SHA256. Nothing else is stored on the server.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import json
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from koshava.constants import SESSION_HARD_LIMIT, SESSION_IDLE, SESSION_RENEW

COOKIE = "koshava_session"
CLOCK_SKEW = timedelta(minutes=5)


@dataclass(frozen=True)
class Session:
    """Who is signed in, since when, and when the cookie was last renewed (UTC)."""

    email: str
    started: datetime
    renewed: datetime


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


class SessionSigner:
    """Issues and checks session cookies with one secret key."""

    def __init__(self, secret: bytes) -> None:
        if not secret:
            raise ValueError("session secret is empty")
        self._secret = secret

    def _sign(self, body: str) -> str:
        return _b64(hmac.new(self._secret, body.encode(), hashlib.sha256).digest())

    def issue(self, session: Session) -> str:
        """The cookie value for this session."""
        payload = {
            "e": session.email,
            "s": int(session.started.timestamp()),
            "r": int(session.renewed.timestamp()),
        }
        body = _b64(json.dumps(payload, separators=(",", ":")).encode())
        return f"{body}.{self._sign(body)}"

    def read(self, token: str, now: datetime) -> Session | None:
        """The session in this cookie, or None if it is forged, damaged or expired."""
        body, _, sig = token.partition(".")
        if not body or not sig or not hmac.compare_digest(sig, self._sign(body)):
            return None
        try:
            raw = json.loads(_unb64(body))
            session = Session(
                email=str(raw["e"]),
                started=datetime.fromtimestamp(int(raw["s"]), UTC),
                renewed=datetime.fromtimestamp(int(raw["r"]), UTC),
            )
        except (ValueError, KeyError, TypeError, binascii.Error):
            return None
        if session.renewed > now + CLOCK_SKEW or session.started > session.renewed:
            return None
        if now - session.renewed > SESSION_IDLE or now - session.started > SESSION_HARD_LIMIT:
            return None
        return session


def start(email: str, now: datetime) -> Session:
    """A new session that starts now."""
    return Session(email=email, started=now, renewed=now)


def renew(session: Session, now: datetime) -> Session | None:
    """A renewed session when the cookie is older than SESSION_RENEW, else None (keep it)."""
    if now - session.renewed < SESSION_RENEW:
        return None
    return Session(email=session.email, started=session.started, renewed=now)
