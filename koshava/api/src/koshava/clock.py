"""Time is injected so tests never read the real clock."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime

from koshava.constants import CLOSES, IST, OPENS, Market

Clock = Callable[[], datetime]
SATURDAY = 5


def system_clock() -> datetime:
    """Now, in UTC."""
    return datetime.now(UTC)


def market_state(now: datetime) -> Market:
    """Open on weekdays between market open and close (IST). Exchange holidays are not known."""
    local = now.astimezone(IST)
    if local.weekday() >= SATURDAY:
        return Market.CLOSED
    return Market.OPEN if OPENS <= local.time() < CLOSES else Market.CLOSED
