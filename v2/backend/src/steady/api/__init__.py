"""The JSON API. Each feature adds its router here."""

from dataclasses import dataclass

from fastapi import APIRouter, HTTPException, status

from steady.api.agent import agent_router
from steady.api.charts import charts_router
from steady.api.health import health_router
from steady.api.indices import indices_router
from steady.api.logos import logos_router
from steady.api.screens import prices_router, screens_router
from steady.api.signals import signals_router
from steady.clock import Clock
from steady.config import Settings
from steady.constants import ALL_METHODS, API_PREFIX, MSG_NOT_FOUND
from steady.services.agent import AgentService
from steady.services.charts import ChartService
from steady.services.indices import IndexService
from steady.services.logos import LogoService
from steady.services.screener import ScreenerService
from steady.signals.engine import SignalEngine


@dataclass(frozen=True)
class Services:
    screener: ScreenerService
    indices: IndexService
    logos: LogoService
    agent: AgentService
    charts: ChartService
    signals: SignalEngine


def api_router(settings: Settings, clock: Clock, services: Services) -> APIRouter:
    router = APIRouter(prefix=API_PREFIX)
    router.include_router(health_router(settings, clock))
    router.include_router(screens_router(services.screener))
    router.include_router(prices_router(services.screener))
    router.include_router(indices_router(services.indices))
    router.include_router(logos_router(services.logos, services.screener))
    router.include_router(agent_router(settings, services.agent))
    router.include_router(charts_router(services.charts, clock))
    router.include_router(signals_router(services.signals))

    @router.api_route("/{rest:path}", methods=ALL_METHODS, include_in_schema=False)
    def unknown(rest: str) -> None:
        # Without this, an unknown API address would fall through to the interface.
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=MSG_NOT_FOUND)

    return router
