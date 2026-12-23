"""Service settings, read from STEADY_* environment variables."""

from datetime import date
from decimal import Decimal
from pathlib import Path

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from steady.constants import (
    AGENT_CAPITAL_RUPEES,
    AGENT_START_DAY,
    DEFAULT_VERSION,
    ENV_PREFIX,
    INDEX_FILE,
    SIGNALS_CAPITAL_RUPEES,
)


class Settings(BaseSettings):
    """What the service needs to start."""

    model_config = SettingsConfigDict(env_prefix=ENV_PREFIX, frozen=True)

    static_dir: Path | None = None
    version: str = DEFAULT_VERSION
    scheduler: bool = False  # run the algo by itself during market hours
    database_url: SecretStr | None = None  # without it, runs and ideas live in memory
    agent_capital: Decimal = Decimal(AGENT_CAPITAL_RUPEES)  # the options agent's paper capital
    agent_start: date = date.fromisoformat(AGENT_START_DAY)
    admin_token: SecretStr | None = None  # needed to turn the agent's kill switch off
    # live prices for the signal engine; both are needed, and are only ever sent to Dhan
    dhan_client_id: SecretStr | None = None
    dhan_access_token: SecretStr | None = None
    signals_capital: Decimal = Decimal(SIGNALS_CAPITAL_RUPEES)  # paper capital, AGENTS.md 10

    @field_validator("static_dir")
    @classmethod
    def _only_a_built_interface(cls, value: Path | None) -> Path | None:
        # A folder without index.html is not a built interface; run as API only.
        if value is not None and not (value / INDEX_FILE).is_file():
            return None
        return value
