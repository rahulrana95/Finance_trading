from datetime import UTC, datetime

import pytest

from koshava.clock import market_state, system_clock
from koshava.constants import Market


def ist(day, hh, mm):
    # IST is UTC+5:30
    total = hh * 60 + mm - 330
    return datetime(2026, 12, day, total // 60, total % 60, tzinfo=UTC)


@pytest.mark.parametrize(
    ("when", "state"),
    [
        (ist(22, 9, 14), Market.CLOSED),
        (ist(22, 9, 15), Market.OPEN),
        (ist(22, 15, 29), Market.OPEN),
        (ist(22, 15, 30), Market.CLOSED),
        (ist(26, 11, 0), Market.CLOSED),  # Saturday
        (ist(27, 11, 0), Market.CLOSED),  # Sunday
        (ist(25, 11, 0), Market.OPEN),  # Friday (holidays are not known)
    ],
)
def test_market_state(when, state):
    assert market_state(when) is state


def test_system_clock_is_aware_utc():
    now = system_clock()
    assert now.tzinfo is UTC
