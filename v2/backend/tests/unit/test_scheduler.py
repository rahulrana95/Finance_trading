"""The schedule: a scan at start if the last one is stale, then one after each weekday close."""

from datetime import UTC, datetime
from decimal import Decimal

from steady.adapters.memory import MemoryStore
from steady.constants import (
    AGENT_JOB_ID,
    AGENT_START_JOB_ID,
    SCREENER_JOB_ID,
    SCREENER_START_JOB_ID,
)
from steady.scheduler import build_scheduler
from steady.services.agent import AgentService
from steady.services.screener import ScreenerService, ScreenInputs
from tests.support import FakeFundamentals, FakePrices

NOW = datetime(2026, 11, 17, 7, 0, tzinfo=UTC)


def test_the_scheduler_has_a_start_scan_and_an_evening_scan():
    screener = ScreenerService(
        ScreenInputs([], FakePrices(), FakeFundamentals()), MemoryStore(), lambda: NOW
    )
    agent = AgentService(None, MemoryStore(), lambda: NOW, Decimal(100_000), NOW.date())  # type: ignore[arg-type]
    scheduler = build_scheduler(screener, agent)
    jobs = {job.id: job for job in scheduler.get_jobs()}
    assert set(jobs) == {SCREENER_START_JOB_ID, SCREENER_JOB_ID, AGENT_START_JOB_ID, AGENT_JOB_ID}
    evening = str(jobs[AGENT_JOB_ID].trigger)
    assert "hour='19,21,23'" in evening
    daily = str(jobs[SCREENER_JOB_ID].trigger)
    assert "day_of_week='mon-fri'" in daily
    assert "hour='18'" in daily
    assert "minute='30'" in daily
    assert str(scheduler.timezone) == "Asia/Kolkata"
