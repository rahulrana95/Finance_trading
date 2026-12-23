"""Today's decision for each algo, from the strategy code in strategies/, cached for a few minutes.

The strategy modules and their Yahoo download are the outer boundary (`SignalSource`); tests
and the end-to-end server swap in a fake there and nowhere else.
"""

from __future__ import annotations

import importlib.util
import logging
import re
import sys
import threading
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from types import ModuleType
from typing import Any, Protocol

from koshava.algos import ALGOS, Algo
from koshava.clock import Clock
from koshava.constants import IST, Action, Freshness, OptionType, Side

log = logging.getLogger(__name__)
DATA_OWNER = "nifty50_9_21_ema_cross_spread_cross_pilot"  # its refresh() updates the shared CSVs
PLAN_LEGS = re.compile(r"SELL (\d+) (PE|CE), BUY (\d+) (PE|CE)")


class SignalSource(Protocol):
    """Runs an algo's own decide(); refresh() downloads the latest prices first."""

    def refresh(self) -> None: ...

    def decide(self, algo: Algo, now: datetime) -> dict[str, Any]: ...


@dataclass(frozen=True)
class Leg:
    side: Side
    strike: int
    option: OptionType

    def to_json(self) -> dict[str, Any]:
        return {"side": self.side.value, "strike": self.strike, "option": self.option.value}


@dataclass(frozen=True)
class StockPick:
    """One stock on a stock algo's list (suggestion only)."""

    symbol: str
    industry: str
    rank: int
    momentum_pct: float
    price: float
    shares: int

    def to_json(self) -> dict[str, Any]:
        return {
            "symbol": self.symbol,
            "industry": self.industry,
            "rank": self.rank,
            "momentumPct": self.momentum_pct,
            "price": self.price,
            "shares": self.shares,
        }


@dataclass(frozen=True)
class Decision:
    """What an algo says now, in one shape for every algo."""

    action: Action
    freshness: Freshness
    checked_at: datetime
    reasons: tuple[str, ...] = ()
    watch: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    legs: tuple[Leg, ...] = ()
    day: str | None = None
    close: float | None = None
    expiry: str | None = None
    days_to_expiry: int | None = None
    stocks: tuple[StockPick, ...] = ()
    next_check: str | None = None

    def to_json(self) -> dict[str, Any]:
        return {
            "action": self.action.value,
            "freshness": self.freshness.value,
            "checkedAt": self.checked_at.isoformat(),
            "reasons": list(self.reasons),
            "watch": list(self.watch),
            "warnings": list(self.warnings),
            "legs": [leg.to_json() for leg in self.legs],
            "day": self.day,
            "close": self.close,
            "expiry": self.expiry,
            "daysToExpiry": self.days_to_expiry,
            "stocks": [p.to_json() for p in self.stocks],
            "nextCheck": self.next_check,
        }


def _legs(raw: dict[str, Any]) -> tuple[Leg, ...]:
    """Hedge first, then the short leg: the order the orders must be placed in."""
    if raw.get("short") is not None and raw.get("hedge") is not None:
        option = OptionType.CALL if raw.get("side") == "CALL" else OptionType.PUT
        return (
            Leg(Side.BUY, int(raw["hedge"]), option),
            Leg(Side.SELL, int(raw["short"]), option),
        )
    for line in raw.get("legs") or ():
        match = PLAN_LEGS.search(str(line))
        if match:
            short, s_type, hedge, h_type = match.groups()
            return (
                Leg(Side.BUY, int(hedge), OptionType(h_type)),
                Leg(Side.SELL, int(short), OptionType(s_type)),
            )
    return ()


def _stocks(raw: dict[str, Any]) -> tuple[StockPick, ...]:
    return tuple(
        StockPick(
            symbol=str(r["symbol"]),
            industry=str(r["industry"]),
            rank=int(r["rank"]),
            momentum_pct=round(float(r["momentumPct"]), 1),
            price=round(float(r["price"]), 2),
            shares=int(r["shares"]),
        )
        for r in raw.get("stocks") or ()
    )


def _texts(raw: dict[str, Any], key: str) -> tuple[str, ...]:
    return tuple(str(x) for x in raw.get(key) or ())


def _opt_str(value: object) -> str | None:
    return None if value is None else str(value)


def normalize(raw: dict[str, Any], checked_at: datetime) -> Decision:
    """Turn any algo's decide() dict into a Decision."""
    reasons = _texts(raw, "reasons")
    stale = any("stale" in r.lower() for r in reasons)
    entering = str(raw.get("action", "")).upper().startswith("ENTER")
    close = raw.get("close")
    days = raw.get("days_to_expiry")
    return Decision(
        action=Action.ENTER if entering and not stale else Action.NO_ENTRY,
        freshness=Freshness.STALE if stale else Freshness.FRESH,
        checked_at=checked_at,
        reasons=reasons,
        watch=_texts(raw, "watch"),
        warnings=_texts(raw, "warnings"),
        legs=_legs(raw),
        day=_opt_str(raw.get("day")),
        close=None if close is None else round(float(close), 2),
        expiry=_opt_str(raw.get("expiry")),
        days_to_expiry=None if days is None else int(days),
        stocks=_stocks(raw),
        next_check=_opt_str(raw.get("next_rebalance")),
    )


def failed(reason: str, checked_at: datetime) -> Decision:
    """No answer means no entry."""
    return Decision(
        action=Action.ERROR,
        freshness=Freshness.STALE,
        checked_at=checked_at,
        reasons=(f"Could not check: {reason}. No answer means no entry.",),
    )


class StrategySignals:
    """Loads each algo's signal.py from the strategies folder and calls its decide()."""

    def __init__(self, strategies_dir: Path) -> None:
        self._dir = strategies_dir
        self._modules: dict[str, ModuleType] = {}

    def _module(self, folder: str) -> ModuleType:
        if folder not in self._modules:
            path = self._dir / folder / "signal.py"
            spec = importlib.util.spec_from_file_location(f"koshava_signal_{folder}", path)
            if spec is None or spec.loader is None:
                raise FileNotFoundError(path)
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            self._modules[folder] = module
        return self._modules[folder]

    def refresh(self) -> None:
        self._module(DATA_OWNER).refresh()

    def decide(self, algo: Algo, now: datetime) -> dict[str, Any]:
        module = self._module(algo.signal_folder)
        result: dict[str, Any] = module.decide(
            None, now=now.astimezone(IST).date(), **algo.signal_kwargs
        )
        return result


@dataclass
class _Cache:
    at: datetime
    decision: Decision


@dataclass
class DecisionService:
    """Caches decisions for `ttl`; downloads prices at most once per `ttl`."""

    source: SignalSource
    clock: Clock
    ttl: timedelta
    _cache: dict[str, _Cache] = field(default_factory=dict)
    _refreshed: datetime | None = None
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def _fresh(self, at: datetime | None, now: datetime) -> bool:
        return at is not None and now - at < self.ttl

    def _refresh(self, now: datetime) -> None:
        if self._fresh(self._refreshed, now):
            return
        self._refreshed = now
        try:
            self.source.refresh()
        except Exception as exc:  # noqa: BLE001 (any download failure: decide on cached data, marked stale by the algo)
            log.warning("price refresh failed: %s", type(exc).__name__)

    def today(self, algo: Algo) -> Decision:
        with self._lock:
            now = self.clock()
            hit = self._cache.get(algo.id)
            if hit is not None and self._fresh(hit.at, now):
                return hit.decision
            self._refresh(now)
            try:
                decision = normalize(self.source.decide(algo, now), now)
            except Exception as exc:  # noqa: BLE001 (a broken algo must not break the page)
                log.warning("decide failed for %s: %s", algo.id, type(exc).__name__)
                decision = failed(type(exc).__name__, now)
            self._cache[algo.id] = _Cache(now, decision)
            return decision

    def warm(self) -> None:
        """Fill the cache for every algo (run once at start-up, off the request path)."""
        for algo in ALGOS:
            self.today(algo)
