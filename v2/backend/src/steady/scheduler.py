"""Runs Drawdown Reversion by itself: after each weekday's close, and at start if the last
scan is stale."""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from steady.constants import (
    MARKET_TIMEZONE,
    SCHEDULE_DAYS,
    SCREEN_HOUR,
    SCREEN_MINUTE,
    SCREENER_JOB_ID,
    SCREENER_START_JOB_ID,
)
from steady.services.screener import ScreenerService


def build_scheduler(screener: ScreenerService) -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone=MARKET_TIMEZONE)
    scheduler.add_job(screener.run_if_stale, id=SCREENER_START_JOB_ID)
    scheduler.add_job(
        screener.run,
        CronTrigger(
            day_of_week=SCHEDULE_DAYS,
            hour=SCREEN_HOUR,
            minute=SCREEN_MINUTE,
            timezone=MARKET_TIMEZONE,
        ),
        id=SCREENER_JOB_ID,
        max_instances=1,
        coalesce=True,
    )
    return scheduler
