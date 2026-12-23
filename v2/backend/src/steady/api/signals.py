"""Live signals: the last check, today's buy recommendations, paper trades and accuracy."""

from typing import Any

from fastapi import APIRouter

from steady.constants import SIGNALS_PATH
from steady.signals.engine import SignalEngine


def signals_router(engine: SignalEngine) -> APIRouter:
    router = APIRouter(prefix=SIGNALS_PATH, tags=["signals"])

    @router.get("")
    def report() -> dict[str, Any]:
        """Buy recommendations (short, medium, long), open and closed paper trades with
        stops and targets, and each horizon's win rate. Paper only: no orders are sent."""
        return engine.report()

    return router
