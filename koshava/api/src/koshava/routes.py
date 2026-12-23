"""Read-only algo endpoints: the list with today's answers, and one algo in full."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status

from koshava.algos import ALGOS, BY_ID, Algo, summary_line
from koshava.clock import Clock, market_state
from koshava.constants import Mode
from koshava.decisions import DecisionService

UNKNOWN_ALGO = "No algo with that id."


def _card(algo: Algo, service: DecisionService, res: dict[str, Any] | None) -> dict[str, Any]:
    return {
        "id": algo.id,
        "name": algo.name,
        "fullName": algo.full_name,
        "trade": algo.trade,
        "stage": algo.stage.value,
        "kind": algo.kind.value,
        "hasBacktest": res is not None,
        "walkForwardPct": algo.walk_forward_pct,
        "summary": algo.summary_text or summary_line(res),
        "today": service.today(algo).to_json(),
    }


def router(
    service: DecisionService,
    results: dict[str, dict[str, Any] | None],
    clock: Clock,
    user: Callable[..., str],
) -> APIRouter:
    api = APIRouter(prefix="/api", dependencies=[Depends(user)])

    @api.get("/algos")
    def list_algos() -> dict[str, Any]:
        return {
            "market": market_state(clock()).value,
            "mode": Mode.PAPER.value,
            "algos": [_card(a, service, results[a.id]) for a in ALGOS],
        }

    @api.get("/algos/{algo_id}")
    def one_algo(algo_id: str) -> dict[str, Any]:
        algo = BY_ID.get(algo_id)
        if algo is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, UNKNOWN_ALGO)
        res = results[algo.id]
        return {**_card(algo, service, res), "rules": list(algo.rules), "results": res}

    return api


def public_router(google_client_id: str) -> APIRouter:
    api = APIRouter(prefix="/api")

    @api.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @api.get("/config")
    def config() -> dict[str, str]:
        return {"googleClientId": google_client_id, "mode": Mode.PAPER.value}

    return api
