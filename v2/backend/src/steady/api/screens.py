"""The market-fall screener: read the latest result, or start a new screen in the background."""

from dataclasses import asdict
from datetime import date

from fastapi import APIRouter, BackgroundTasks, HTTPException, status

from steady.api.schemas import CloseOut, ScreenStateOut
from steady.constants import MSG_UNKNOWN_STOCK, SCREENS_PATH
from steady.ports import PriceSourceError
from steady.services.screener import ScreenerService, ScreenState


def to_out(state: ScreenState) -> ScreenStateOut:
    return ScreenStateOut.model_validate(asdict(state))


def screens_router(screener: ScreenerService) -> APIRouter:
    router = APIRouter(prefix=SCREENS_PATH, tags=["screens"])

    @router.get("/latest")
    def latest() -> ScreenStateOut:
        return to_out(screener.state())

    @router.post("", status_code=status.HTTP_202_ACCEPTED)
    def start(tasks: BackgroundTasks) -> ScreenStateOut:
        if screener.start():
            tasks.add_task(screener.execute)
        return to_out(screener.state())

    @router.get("/prices/{symbol}")
    def prices(symbol: str, start: date | None = None, end: date | None = None) -> list[CloseOut]:
        """Daily closes for the charts, between two dates if given."""
        if not screener.known(symbol):
            raise HTTPException(status.HTTP_404_NOT_FOUND, f"{MSG_UNKNOWN_STOCK} {symbol}")
        try:
            closes = screener.closes(symbol)
        except PriceSourceError as error:
            raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(error)) from error
        return [
            CloseOut(day=c.day.isoformat(), close=round(c.close, 2))
            for c in closes
            if (start is None or c.day >= start) and (end is None or c.day <= end)
        ]

    return router
