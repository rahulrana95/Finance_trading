"""The options paper agent: its latest snapshot, and the kill switch."""

import hmac
from typing import Any

from fastapi import APIRouter, Header, HTTPException, status
from pydantic import BaseModel

from steady.config import Settings
from steady.constants import AGENT_PATH, KILL_SWITCH_PATH, MSG_ADMIN_ONLY, OWNER_HEADER
from steady.services.agent import AgentService


class KillSwitchIn(BaseModel):
    on: bool


class KillSwitchOut(BaseModel):
    on: bool


def agent_router(settings: Settings, agent: AgentService) -> APIRouter:
    router = APIRouter(prefix=AGENT_PATH, tags=["agent"])

    @router.get("")
    def latest() -> dict[str, Any]:
        """The agent's latest run (account, open and closed trades, every day's decision,
        the market and data health); status "waiting" until its first trading day."""
        found = agent.latest()
        if found is None:
            return {"status": "starting", "killSwitch": agent.kill_switch_on()}
        return found

    @router.post(KILL_SWITCH_PATH)
    def kill_switch(
        body: KillSwitchIn, token: str | None = Header(default=None, alias=OWNER_HEADER)
    ) -> KillSwitchOut:
        """Anyone may stop new trades; only the owner (admin token) may allow them again."""
        if not body.on and not _is_owner(settings, token):
            raise HTTPException(status.HTTP_403_FORBIDDEN, MSG_ADMIN_ONLY)
        agent.set_kill_switch(body.on)
        return KillSwitchOut(on=agent.kill_switch_on())

    return router


def _is_owner(settings: Settings, token: str | None) -> bool:
    if settings.admin_token is None or token is None:
        return False
    return hmac.compare_digest(settings.admin_token.get_secret_value(), token)
