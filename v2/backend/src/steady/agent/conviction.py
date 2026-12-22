"""Conviction: a 0-100 score for one hedged option-selling candidate, from that day's chain.

Every part is a plain, checkable number; the weights are starting values to be checked
against paper results, not fitted on them. Uses only data known at the day's close.

| Part | Most points | Full marks when |
|---|---|---|
| Beyond the expected move | 25 | short strike 1.6+ expected moves from the forward |
| Open interest wall | 20 | the type's biggest OI sits between short strike and forward |
| Change in OI | 15 | all the day's new OI of the type was added in that zone |
| Credit for the risk | 15 | credit is 25%+ of the hedge width |
| Liquidity | 10 | 20,000+ contracts traded in the thinnest leg |
| Delta | 15 | short delta 0.05 or lower |
"""

import math
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from fintrade.backtest.candidates import Candidate
from fintrade.backtest.data import DECISION_TIME, DEFAULT_RATE, DayBars, chain_points
from fintrade.core.bars import DailyContractBar, OptionType
from fintrade.core.instruments import Side
from fintrade.core.pricing.black76 import time_to_expiry_years
from fintrade.core.pricing.chain import chain_greeks
from fintrade.core.timezone import IST

MIN_PRICE = Decimal("0.05")
EXPECTED_MOVE_POINTS, EXPECTED_MOVE_FROM, EXPECTED_MOVE_FULL = 25.0, 0.8, 1.6
OI_WALL_POINTS = 20.0
OI_CHANGE_POINTS = 15.0
CREDIT_POINTS, CREDIT_FROM, CREDIT_FULL = 15.0, 0.08, 0.25
LIQUIDITY_POINTS, LIQUIDITY_FULL = 10.0, 20_000
DELTA_POINTS, DELTA_ZERO, DELTA_FULL = 15.0, 0.13, 0.05
LAKH = 100_000


@dataclass(frozen=True)
class Part:
    name: str
    points: float
    most: float
    detail: str


@dataclass(frozen=True)
class Market:
    """The day's chain for one expiry, as the score needs it."""

    day: date
    expiry: date
    forward: float
    atm_iv: float
    years: float
    bars: DayBars

    @property
    def expected_move(self) -> float:
        return self.forward * self.atm_iv * math.sqrt(self.years)


@dataclass(frozen=True)
class Scored:
    candidate: Candidate
    score: int
    parts: tuple[Part, ...]
    credit: Decimal  # per unit, at the day's marks
    lot_size: int

    @property
    def max_loss(self) -> Decimal:
        """Rupees lost if price ends beyond the hedge, before costs."""
        lots = self.candidate.position.lots
        return (self.candidate.width - self.credit) * self.lot_size * lots


def market_of(day: date, bars: DayBars, expiry: date) -> Market | None:
    points = chain_points(bars, expiry)
    if not points:
        return None
    years = time_to_expiry_years(datetime.combine(day, DECISION_TIME, tzinfo=IST), expiry)
    chain = chain_greeks(list(points.values()), years, DEFAULT_RATE, MIN_PRICE)
    if not chain.by_strike:
        return None
    atm = min(chain.by_strike, key=lambda k: abs(float(k) - chain.forward))
    return Market(day, expiry, chain.forward, chain.by_strike[atm].iv, years, bars)


def clamp(value: float) -> float:
    return min(1.0, max(0.0, value))


def lakh(units: int) -> str:
    return f"{units / LAKH:,.1f} L"


def score(candidate: Candidate, market: Market) -> Scored:
    shorts = [leg for leg in candidate.position.legs if leg.side is Side.SELL]
    sides = [_side(market, leg.contract.option_type, leg.contract.strike) for leg in shorts]
    bars = [market.bars[leg.contract] for leg in candidate.position.legs]
    credit = sum(
        (b.mark if leg.side is Side.SELL else -b.mark)
        for leg, b in zip(candidate.position.legs, bars, strict=True)
    )
    credit = Decimal(credit)
    parts = (
        _expected_move(min(s.sigmas for s in sides), market),
        _average("Open interest wall", OI_WALL_POINTS, [s.wall for s in sides]),
        _average("Change in open interest", OI_CHANGE_POINTS, [s.change for s in sides]),
        _credit(credit, candidate.width),
        _liquidity(min(b.contracts_traded for b in bars)),
        _delta(float(max(candidate.short_deltas.values()))),
    )
    total = round(sum(p.points for p in parts))
    lot = next(b.lot_size for b in bars if b.lot_size)
    return Scored(candidate, total, parts, credit, lot)


@dataclass(frozen=True)
class _Side:
    sigmas: float
    wall: tuple[float, str]
    change: tuple[float, str]


def _side(market: Market, kind: OptionType, short: Decimal) -> _Side:
    same = [
        b for c, b in market.bars.items() if c.expiry == market.expiry and c.option_type is kind
    ]
    zone = [b for b in same if _between(float(b.strike or 0), float(short), market.forward)]
    name = "put" if kind is OptionType.PUT else "call"
    return _Side(
        abs(market.forward - float(short)) / market.expected_move,
        _wall(name, short, zone, same),
        _change(name, short, zone, same),
    )


def _between(strike: float, short: float, forward: float) -> bool:
    return min(short, forward) <= strike < max(short, forward) or strike == short


def _wall(
    name: str, short: Decimal, zone: list[DailyContractBar], same: list[DailyContractBar]
) -> tuple[float, str]:
    top = max((b.open_interest for b in same), default=0)
    best = max(zone, key=lambda b: b.open_interest, default=None)
    if not top or best is None:
        return 0.0, f"No {name} open interest near {short:.0f}"
    share = best.open_interest / top
    return share, (
        f"Biggest {name} OI between {short:.0f} and the forward: {best.strike:.0f} "
        f"({lakh(best.open_interest)} shares, {share:.0%} of the largest {name} OI)"
    )


def _change(
    name: str, short: Decimal, zone: list[DailyContractBar], same: list[DailyContractBar]
) -> tuple[float, str]:
    added = sum(max(b.change_in_oi, 0) for b in same)
    net = sum(b.change_in_oi for b in zone)
    if net <= 0 or not added:
        return 0.0, f"{name.title()} OI between {short:.0f} and the forward fell by {lakh(-net)}"
    share = min(sum(max(b.change_in_oi, 0) for b in zone) / added, 1.0)
    return share, (
        f"{name.title()} writers added {lakh(net)} shares between {short:.0f} and the forward "
        f"today ({share:.0%} of all new {name} OI)"
    )


def _average(name: str, most: float, values: list[tuple[float, str]]) -> Part:
    share = sum(v for v, _ in values) / len(values)
    return Part(name, most * share, most, "; ".join(d for _, d in values))


def _expected_move(sigmas: float, market: Market) -> Part:
    share = clamp((sigmas - EXPECTED_MOVE_FROM) / (EXPECTED_MOVE_FULL - EXPECTED_MOVE_FROM))
    move = market.expected_move / market.forward
    return Part(
        "Beyond the expected move",
        EXPECTED_MOVE_POINTS * share,
        EXPECTED_MOVE_POINTS,
        f"Short strike is {sigmas:.2f} expected moves away (expected move to expiry "
        f"±{move:.1%}, from ATM IV {market.atm_iv:.1%})",
    )


def _credit(credit: Decimal, width: Decimal) -> Part:
    ratio = float(credit / width)
    share = clamp((ratio - CREDIT_FROM) / (CREDIT_FULL - CREDIT_FROM))
    return Part(
        "Credit for the risk",
        CREDIT_POINTS * share,
        CREDIT_POINTS,
        f"Credit ₹{credit:.2f} is {ratio:.0%} of the {width:.0f}-point hedge",
    )


def _liquidity(contracts: int) -> Part:
    return Part(
        "Liquidity",
        LIQUIDITY_POINTS * clamp(contracts / LIQUIDITY_FULL),
        LIQUIDITY_POINTS,
        f"Thinnest leg traded {contracts:,} contracts today",
    )


def _delta(delta: float) -> Part:
    share = clamp((DELTA_ZERO - delta) / (DELTA_ZERO - DELTA_FULL))
    return Part(
        "Delta", DELTA_POINTS * share, DELTA_POINTS, f"Short delta {delta:.3f} (limit 0.12)"
    )
