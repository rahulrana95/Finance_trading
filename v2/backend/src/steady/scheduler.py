"""Runs the algos by themselves: live signals every 5 minutes in market hours;
Drawdown Reversion after each weekday's close (and at start
if the last scan is stale); the options agent at start and three times each weekday evening,
once NSE has posted the day's F&O file."""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from steady.constants import (
    AGENT_JOB_ID,
    AGENT_RUN_HOURS,
    AGENT_RUN_MINUTE,
    AGENT_START_JOB_ID,
    MARKET_TIMEZONE,
    SCHEDULE_DAYS,
    SCREEN_HOUR,
    SCREEN_MINUTE,
    SCREENER_JOB_ID,
    SCREENER_START_JOB_ID,
    SIGNALS_CRON_HOURS,
    SIGNALS_EVERY_MINUTES,
    SIGNALS_JOB_ID,
)
from steady.services.agent import AgentService
from steady.services.screener import ScreenerService
from steady.signals.engine import SignalEngine


def build_scheduler(
    screener: ScreenerService, agent: AgentService, signals: SignalEngine
) -> BackgroundScheduler:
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
    scheduler.add_job(agent.cycle, id=AGENT_START_JOB_ID)
    scheduler.add_job(
        agent.cycle,
        CronTrigger(
            day_of_week=SCHEDULE_DAYS,
            hour=AGENT_RUN_HOURS,
            minute=AGENT_RUN_MINUTE,
            timezone=MARKET_TIMEZONE,
        ),
        id=AGENT_JOB_ID,
        max_instances=1,
        coalesce=True,
    )
    # live signals every 5 minutes; the engine itself skips times outside 09:15-15:30
    scheduler.add_job(
        signals.tick,
        CronTrigger(
            day_of_week=SCHEDULE_DAYS,
            hour=SIGNALS_CRON_HOURS,
            minute=f"*/{SIGNALS_EVERY_MINUTES}",
            timezone=MARKET_TIMEZONE,
        ),
        id=SIGNALS_JOB_ID,
        max_instances=1,
        coalesce=True,
    )
    return scheduler
