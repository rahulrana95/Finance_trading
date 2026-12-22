"""Builds the Steady service: JSON API under /api, the built interface everywhere else."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from dataclasses import dataclass

from fastapi import FastAPI

from steady.adapters.memory import MemoryStore
from steady.adapters.nse_indices import NseIndices
from steady.adapters.nse_options import NseOptionDays, new_nse_client
from steady.adapters.seed import load_universe
from steady.adapters.yahoo import YahooPriceSource, new_client
from steady.adapters.yahoo_candles import YahooCandles
from steady.adapters.yahoo_fundamentals import YahooFundamentals
from steady.adapters.yahoo_logos import YahooLogos
from steady.api import Services, api_router
from steady.clock import Clock, utc_now
from steady.config import Settings
from steady.constants import DOCS_PATH, OPENAPI_PATH, SERVICE_NAME
from steady.db.engine import make_engine
from steady.db.migrate import upgrade
from steady.db.store import SqlStore
from steady.middleware import add_middleware
from steady.ports import (
    CandleSource,
    FundamentalsSource,
    IndexSource,
    LogoSource,
    OptionDataSource,
    PriceSource,
    Store,
)
from steady.scheduler import build_scheduler
from steady.services.agent import AgentService
from steady.services.cache import CachedFundamentals, CachedPrices
from steady.services.charts import ChartService
from steady.services.indices import IndexService
from steady.services.logos import LogoService
from steady.services.screener import ScreenerService, ScreenInputs
from steady.web.spa import mount_interface


def make_store(settings: Settings) -> Store:
    if settings.database_url is None:
        return MemoryStore()
    url = settings.database_url.get_secret_value()
    upgrade(url)
    return SqlStore(make_engine(url))


@dataclass(frozen=True)
class Sources:
    """Outside data sources; any left as None uses the real one (tests pass fakes)."""

    prices: PriceSource | None = None
    fundamentals: FundamentalsSource | None = None
    indices: IndexSource | None = None
    logos: LogoSource | None = None
    options: OptionDataSource | None = None
    candles: CandleSource | None = None


def create_app(settings: Settings, clock: Clock = utc_now, sources: Sources = Sources()) -> FastAPI:
    source = sources.prices or YahooPriceSource(new_client(), clock)
    store = make_store(settings)
    results = sources.fundamentals or YahooFundamentals(new_client(), clock)
    universe = load_universe()
    inputs = ScreenInputs(
        universe,
        CachedPrices(source, store, clock),
        CachedFundamentals(results, store, clock),
    )
    screener = ScreenerService(inputs, store, clock)
    index_service = IndexService(sources.indices or NseIndices(new_client()), store, clock)
    logo_service = LogoService(sources.logos or YahooLogos(new_client()), store, clock)
    agent = AgentService(
        sources.options or NseOptionDays(new_nse_client(), clock),
        store,
        clock,
        settings.agent_capital,
        settings.agent_start,
    )

    charts = ChartService(sources.candles or YahooCandles(new_client()), store, clock, universe)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        scheduler = build_scheduler(screener, agent) if settings.scheduler else None
        if scheduler:
            scheduler.start()
        yield
        if scheduler:
            scheduler.shutdown(wait=False)
        store.close()

    app = FastAPI(
        title=SERVICE_NAME.title(),
        version=settings.version,
        docs_url=DOCS_PATH,
        openapi_url=OPENAPI_PATH,
        redoc_url=None,
        lifespan=lifespan,
    )
    app.state.store, app.state.screener, app.state.agent = store, screener, agent
    add_middleware(app)
    app.include_router(
        api_router(settings, clock, Services(screener, index_service, logo_service, agent, charts))
    )
    mount_interface(app, settings.static_dir)  # last: it answers every remaining address
    return app


app = create_app(Settings())
