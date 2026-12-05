"""Company logos, served from the app's own database."""

from fastapi import APIRouter, HTTPException, Response, status

from steady.constants import LOGO_CACHE_SECONDS, LOGOS_PATH, MSG_NOT_FOUND
from steady.services.logos import LogoService
from steady.services.screener import ScreenerService


def logos_router(logos: LogoService, screener: ScreenerService) -> APIRouter:
    router = APIRouter(prefix=LOGOS_PATH, tags=["logos"])

    @router.get("/{symbol}", response_class=Response)
    def logo(symbol: str) -> Response:
        """The company's small icon; 404 when the stock is unknown or has none."""
        found = logos.logo(symbol) if screener.known(symbol) else None
        if found is None or found.image is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, MSG_NOT_FOUND)
        headers = {"Cache-Control": f"public, max-age={LOGO_CACHE_SECONDS}"}
        return Response(found.image, media_type=found.content_type, headers=headers)

    return router
