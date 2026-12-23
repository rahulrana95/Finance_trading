"""Koshava for end-to-end tests: the real app, with only the outer boundaries faked.

Faked: Google's token check (a credential 'good:<email>' signs that email in) and the
strategy code (fixed answers below). Everything else is the real server: sessions,
cookies, CSRF, caching, results.json files from strategies/, static files.

Run: uv run --project ../api python server.py  (serves on 127.0.0.1:4310)
"""

from __future__ import annotations

import os
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import uvicorn
from pydantic import SecretStr

from koshava.algos import Algo
from koshava.app import create_app
from koshava.config import Settings
from koshava.google_auth import AuthError

HERE = Path(__file__).resolve().parent
PORT = int(os.environ.get("KOSHAVA_E2E_PORT", "4310"))
OWNER = "owner@example.com"
# 15:20 IST on Tuesday 22 Dec 2026: inside the entry window.
NOW = datetime(2026, 12, 22, 9, 50, tzinfo=UTC)

BASE: dict[str, Any] = {
    "day": "2026-12-22",
    "close": 25313.25,
    "expiry": "2026-12-29",
    "days_to_expiry": 7,
}

ANSWERS: dict[str, dict[str, Any]] = {
    "trend-rider": {
        **BASE,
        "action": "ENTER (bull put spread)",
        "reasons": ["EMA 9 crossed above EMA 21", "MACD histogram turned green"],
        "watch": [],
        "short": 25050,
        "hedge": 24850,
    },
    "swing-pilot": {
        **BASE,
        "action": "NO ENTRY",
        "reasons": ["no EMA cross today"],
        "watch": ["EMA: a close below about 24,239 makes a DOWN cross (call side)"],
        "short": 25450,
        "hedge": 25250,
    },
    "up-pilot": {
        **BASE,
        "action": "NO ENTRY",
        "reasons": ["data is STALE: last bar 2026-12-18"],
        "watch": [],
    },
    "green-flip": {
        **BASE,
        "action": "NO ENTRY",
        "reasons": ["histogram is still red"],
        "legs": ["Plan: SELL 25000 PE, BUY 24800 PE"],
        "warnings": ["Budget day this week: wider moves are likely"],
    },
    "momentum-rider": {
        "day": "2026-12-22",
        "close": 25313.25,
        "action": "NO ENTRY",
        "kind": "stocks",
        "reasons": ["Nifty 25,313 vs its 200-day average 24,013: above, so stay invested."],
        "watch": ["Next monthly check: 2026-12-31 after the close."],
        "stocks": [
            {
                "symbol": "ATHERENERG",
                "industry": "Automobile and Auto Components",
                "rank": 1,
                "momentumPct": 106.0,
                "price": 2145.2,
                "shares": 23,
            },
            {
                "symbol": "CUPID",
                "industry": "Fast Moving Consumer Goods",
                "rank": 2,
                "momentumPct": 101.4,
                "price": 408.45,
                "shares": 122,
            },
        ],
        "next_rebalance": "2026-12-31",
    },
}


class Verifier:
    def verify(self, credential: str) -> str:
        if credential.startswith("good:"):
            return credential.removeprefix("good:")
        raise AuthError("token rejected")


class Signals:
    def refresh(self) -> None:
        return None

    def decide(self, algo: Algo, now: datetime) -> dict[str, Any]:
        if algo.id not in ANSWERS:
            raise RuntimeError("strategy failed")
        return ANSWERS[algo.id]


def build(static_dir: Path) -> Any:
    settings = Settings(
        google_client_id="e2e-client.apps.googleusercontent.com",
        allowed_emails=OWNER,
        session_secret=SecretStr("e2e-only-secret-" + "x" * 32),
        cookie_secure=False,
        static_dir=static_dir,
    )
    return create_app(settings, verifier=Verifier(), signals=Signals(), clock=lambda: NOW)


if __name__ == "__main__":
    static = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "web" / "dist" / "web" / "browser"
    uvicorn.run(build(static), host="127.0.0.1", port=PORT, log_level="warning")
