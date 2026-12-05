"""Live charts: the symbols, their bars at any interval, and recorded chart periods."""

from datetime import datetime
from typing import Literal

from fastapi import APIRouter, HTTPException, Response, status
from pydantic import BaseModel, Field, model_validator

from steady.api.schemas import CamelModel
from steady.clock import Clock
from steady.constants import (
    CANDLES_PATH,
    MSG_NOT_FOUND,
    MSG_UNKNOWN_STOCK,
    SNAPSHOT_MAX_COLUMNS,
    SNAPSHOT_MAX_ROWS,
    SNAPSHOT_NAME_MAX,
    SNAPSHOT_NOTE_MAX,
    SNAPSHOTS_PATH,
    SYMBOLS_PATH,
)
from steady.domain import ChartSnapshot
from steady.ports import CandleError
from steady.services.charts import ChartService

Number = float | None


class SymbolOut(BaseModel):
    symbol: str
    name: str
    kind: Literal["index", "stock"]


class CandleOut(BaseModel):
    t: int  # bar start, milliseconds since 1970 (what chart libraries take)
    o: float
    h: float
    l: float  # noqa: E741 - the usual short name for a bar's low
    c: float
    v: float


class CandlesOut(BaseModel):
    symbol: str
    interval: str
    source: str
    live: bool
    candles: list[CandleOut]


class IndicatorIn(BaseModel):
    name: str = Field(min_length=1, max_length=32)
    params: list[float] = Field(max_length=10)
    figures: list[str] = Field(max_length=10)


class PeriodIn(BaseModel):
    start: int
    end: int
    rows: list[list[Number]]


class SnapshotBody(BaseModel):
    """What the chart recorded: the indicators with their settings, the column names, and
    for each selected period one row per bar (time first, then the columns)."""

    indicators: list[IndicatorIn] = Field(max_length=20)
    columns: list[str] = Field(min_length=1, max_length=SNAPSHOT_MAX_COLUMNS)
    periods: list[PeriodIn] = Field(min_length=1, max_length=50)

    @model_validator(mode="after")
    def _fits(self) -> "SnapshotBody":
        rows = [row for p in self.periods for row in p.rows]
        if len(rows) > SNAPSHOT_MAX_ROWS:
            raise ValueError(f"at most {SNAPSHOT_MAX_ROWS} bars can be recorded at once")
        if any(len(row) != len(self.columns) for row in rows):
            raise ValueError("every row needs one value per column")
        if any(p.end < p.start for p in self.periods):
            raise ValueError("a period must end after it starts")
        return self


class SnapshotIn(BaseModel):
    name: str = Field(min_length=1, max_length=SNAPSHOT_NAME_MAX)
    symbol: str
    interval: str
    note: str = Field(default="", max_length=SNAPSHOT_NOTE_MAX)
    body: SnapshotBody


class SnapshotSummary(CamelModel):
    id: int
    created_at: datetime
    name: str
    symbol: str
    interval: str
    note: str
    periods: int
    bars: int


class SnapshotOut(SnapshotSummary):
    body: SnapshotBody


def _summary(s: ChartSnapshot) -> dict[str, object]:
    periods = s.body["periods"]
    return {
        "id": s.id,
        "created_at": s.created_at,
        "name": s.name,
        "symbol": s.symbol,
        "interval": s.interval,
        "note": s.note,
        "periods": len(periods),
        "bars": sum(len(p["rows"]) for p in periods),
    }


def charts_router(charts: ChartService, clock: Clock) -> APIRouter:
    router = APIRouter(tags=["charts"])

    @router.get(SYMBOLS_PATH)
    def symbols() -> list[SymbolOut]:
        """Every index and stock the charts can show."""
        return [SymbolOut(symbol=s, name=n, kind=k) for s, n, k in charts.symbols]  # type: ignore[arg-type]

    @router.get(CANDLES_PATH + "/{symbol}")
    def candles(symbol: str, interval: str = "1d") -> CandlesOut:
        """Bars for one symbol, as much history as the source gives for the interval."""
        if not charts.known(symbol):
            raise HTTPException(status.HTTP_404_NOT_FOUND, MSG_UNKNOWN_STOCK)
        if not charts.interval_ok(interval):
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Unknown interval")
        try:
            bars = charts.candles(symbol, interval)
        except CandleError as error:
            raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, str(error)) from error
        return CandlesOut(
            symbol=symbol,
            interval=interval,
            source=charts.source_name,
            live=charts.live,
            candles=[
                CandleOut(
                    t=int(b.at.timestamp() * 1000),
                    o=b.open,
                    h=b.high,
                    l=b.low,
                    c=b.close,
                    v=b.volume,
                )
                for b in bars
            ],
        )

    router.include_router(snapshots_router(charts, clock))
    return router


def snapshots_router(charts: ChartService, clock: Clock) -> APIRouter:
    router = APIRouter(prefix=SNAPSHOTS_PATH, tags=["charts"])

    @router.get("")
    def snapshots() -> list[SnapshotSummary]:
        """Saved chart periods, newest first."""
        return [SnapshotSummary.model_validate(_summary(s)) for s in charts.snapshots()]

    @router.get("/{snapshot_id}")
    def snapshot(snapshot_id: int) -> SnapshotOut:
        found = charts.snapshot(snapshot_id)
        if found is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, MSG_NOT_FOUND)
        return SnapshotOut.model_validate({**_summary(found), "body": found.body})

    @router.post("", status_code=status.HTTP_201_CREATED)
    def save(body: SnapshotIn) -> SnapshotSummary:
        """Saves the recorded periods with every indicator's values and settings."""
        if not charts.known(body.symbol):
            raise HTTPException(status.HTTP_404_NOT_FOUND, MSG_UNKNOWN_STOCK)
        if not charts.interval_ok(body.interval):
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Unknown interval")
        saved = charts.save(
            ChartSnapshot(
                None,
                clock(),
                body.name.strip(),
                body.symbol,
                body.interval,
                body.note.strip(),
                body.body.model_dump(),
            )
        )
        return SnapshotSummary.model_validate(_summary(saved))

    @router.delete("/{snapshot_id}", status_code=status.HTTP_204_NO_CONTENT)
    def remove(snapshot_id: int) -> Response:
        if not charts.delete(snapshot_id):
            raise HTTPException(status.HTTP_404_NOT_FOUND, MSG_NOT_FOUND)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return router
