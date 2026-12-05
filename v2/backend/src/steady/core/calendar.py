"""Market hours. Exchange holidays are not known yet, so a holiday counts as a trading day."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from steady.constants import MARKET_CLOSE, MARKET_TIMEZONE

SATURDAY = 5


def last_market_close(now: datetime) -> datetime:
    """The most recent weekday close (15:30 India time) at or before `now`."""
    local = now.astimezone(ZoneInfo(MARKET_TIMEZONE))
    close = local.replace(hour=MARKET_CLOSE[0], minute=MARKET_CLOSE[1], second=0, microsecond=0)
    if local < close:
        close -= timedelta(days=1)
    while close.weekday() >= SATURDAY:
        close -= timedelta(days=1)
    return close
