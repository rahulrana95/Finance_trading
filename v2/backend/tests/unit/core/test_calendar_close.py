"""The most recent market close, so saved prices are reused only when nothing can have changed."""

from datetime import UTC, datetime

import pytest

from steady.core.calendar import last_market_close


@pytest.mark.parametrize(
    ("utc", "expected_local"),
    [
        (datetime(2026, 12, 4, 10, 30, tzinfo=UTC), "2026-12-04 15:30"),  # Fri 16:00 IST
        (datetime(2026, 12, 4, 9, 0, tzinfo=UTC), "2026-12-03 15:30"),  # Fri 14:30 IST
        (datetime(2026, 12, 5, 6, 0, tzinfo=UTC), "2026-12-04 15:30"),  # Saturday
        (datetime(2026, 12, 7, 3, 0, tzinfo=UTC), "2026-12-04 15:30"),  # Monday morning
        (datetime(2026, 12, 4, 10, 0, tzinfo=UTC), "2026-12-04 15:30"),  # exactly at the close
    ],
)
def test_last_close(utc: datetime, expected_local: str):
    assert last_market_close(utc).strftime("%Y-%m-%d %H:%M") == expected_local
