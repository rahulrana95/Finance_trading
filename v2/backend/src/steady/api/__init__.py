"""The JSON API. Each feature adds its router here."""

from fastapi import APIRouter, HTTPException, status

from steady.api.health import health_router
from steady.api.indices import indices_router
from steady.api.logos import logos_router
from steady.api.screens import prices_router, screens_router
from steady.clock import Clock
from steady.config import Settings
from steady.constants import ALL_METHODS, API_PREFIX, MSG_NOT_FOUND
from steady.services.indices import IndexService
from steady.services.logos import LogoService
from steady.services.screener import ScreenerService


def api_router(
    settings: Settings,
    clock: Clock,
    screener: ScreenerService,
    indices: IndexService,
    logos: LogoService,
) -> APIRouter:
    router = APIRouter(prefix=API_PREFIX)
    router.include_router(health_router(settings, clock))
    router.include_router(screens_router(screener))
    router.include_router(prices_router(screener))
    router.include_router(indices_router(indices))
    router.include_router(logos_router(logos, screener))

    @router.api_route("/{rest:path}", methods=ALL_METHODS, include_in_schema=False)
    def unknown(rest: str) -> None:
        # Without this, an unknown API address would fall through to the interface.
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=MSG_NOT_FOUND)

    return router
