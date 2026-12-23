"""Names and numbers shared with the web app. The values live in koshava/contract/enums.json;
tests/test_constants.py fails if anything here drifts from that file."""

from __future__ import annotations

from datetime import time, timedelta
from enum import StrEnum
from zoneinfo import ZoneInfo


class Action(StrEnum):
    ENTER = "enter"
    NO_ENTRY = "no_entry"
    ERROR = "error"


class Freshness(StrEnum):
    FRESH = "fresh"
    STALE = "stale"


class Market(StrEnum):
    OPEN = "open"
    CLOSED = "closed"


class Stage(StrEnum):
    PAPER_CANDIDATE = "paper_candidate"
    RESEARCH = "research"


class Side(StrEnum):
    BUY = "buy"
    SELL = "sell"


class OptionType(StrEnum):
    PUT = "PE"
    CALL = "CE"


class AlgoKind(StrEnum):
    OPTIONS = "options"
    STOCKS = "stocks"


class Mode(StrEnum):
    PAPER = "paper"
    LIVE = "live"


SESSION_IDLE_DAYS = 30
SESSION_RENEW_HOURS = 12
SESSION_HARD_LIMIT_DAYS = 180
STALE_AFTER_MINUTES = 5
CHECK_START = "15:00"
CHECK_END = "15:25"
CHECK_EVERY_MINUTES = 5
MARKET_OPEN = "09:15"
MARKET_CLOSE = "15:30"
TIMEZONE = "Asia/Kolkata"
MIN_CREDIT_POINTS = 10
SPREAD_WIDTH_POINTS = 200
LOT_SIZE = 65
DEFAULT_LOTS = 115
CAPITAL_RUPEES = 5_000_000
WALK_FORWARD_PCT = 7.6
CSRF_HEADER = "X-Koshava"
IST_OFFSET_MINUTES = 330  # India has no daylight saving

IST = ZoneInfo(TIMEZONE)
SESSION_IDLE = timedelta(days=SESSION_IDLE_DAYS)
SESSION_RENEW = timedelta(hours=SESSION_RENEW_HOURS)
SESSION_HARD_LIMIT = timedelta(days=SESSION_HARD_LIMIT_DAYS)
OPENS = time.fromisoformat(MARKET_OPEN)
CLOSES = time.fromisoformat(MARKET_CLOSE)

ENUMS: dict[str, type[StrEnum]] = {
    "Action": Action,
    "Freshness": Freshness,
    "Market": Market,
    "Stage": Stage,
    "Side": Side,
    "OptionType": OptionType,
    "Mode": Mode,
    "AlgoKind": AlgoKind,
}
