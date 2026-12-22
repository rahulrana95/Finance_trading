"""Builds the FastAPI app from its parts. Every outside dependency is passed in."""

from __future__ import annotations

import threading
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import timedelta

from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware

from koshava import auth, routes, web
from koshava.algos import ALGOS, results
from koshava.clock import Clock, system_clock
from koshava.config import Settings
from koshava.decisions import DecisionService, SignalSource, StrategySignals
from koshava.google_auth import GoogleTokenVerifier, TokenVerifier
from koshava.headers import security_headers

GZIP_MIN_BYTES = 1024


def create_app(
    settings: Settings,
    *,
    verifier: TokenVerifier | None = None,
    signals: SignalSource | None = None,
    clock: Clock = system_clock,
    warm: bool = True,
) -> FastAPI:
    service = DecisionService(
        source=signals or StrategySignals(settings.strategies_dir),
        clock=clock,
        ttl=timedelta(seconds=settings.decision_ttl_seconds),
    )
    saved = {a.id: results(settings.strategies_dir, a) for a in ALGOS}
    ctx = auth.AuthContext(
        settings=settings,
        verifier=verifier or GoogleTokenVerifier(settings.google_client_id),
        clock=clock,
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        if warm:
            threading.Thread(target=service.warm, name="warm-decisions", daemon=True).start()
        yield

    app = FastAPI(title="Koshava", docs_url=None, redoc_url=None, lifespan=lifespan)
    app.middleware("http")(security_headers)
    app.add_middleware(GZipMiddleware, minimum_size=GZIP_MIN_BYTES)
    app.include_router(routes.public_router(settings.google_client_id))
    app.include_router(auth.router(ctx))
    app.include_router(routes.router(service, saved, clock, auth.user_dependency(ctx)))
    if settings.static_dir is not None:
        app.include_router(web.router(settings.static_dir))
    return app
