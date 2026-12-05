"""Synthetic Nifty option chains (Black-76 at a flat volatility) for the options agent."""

from collections.abc import Callable
from dataclasses import replace
from datetime import date
from decimal import Decimal

from fintrade.backtest.data import DayBars, option_contract
from fintrade.core.bars import ContractKind, DailyContractBar, OptionType
from fintrade.core.pricing.black76 import price

LOT = 65
RATE = 0.065
STEP = 50

Shape = Callable[[OptionType, int], int]


def flat(value: int) -> Shape:
    return lambda _kind, _strike: value


FLAT_OI = flat(1_000_000)
NO_CHANGE = flat(0)


def bar(  # noqa: PLR0913 - every field a test may set
    day: date,
    expiry: date,
    kind: OptionType,
    strike: int,
    px: Decimal,
    *,
    contracts: int = 50_000,
    oi: int = 1_000_000,
    change: int = 0,
    lot: int | None = LOT,
) -> DailyContractBar:
    return DailyContractBar(
        trade_date=day,
        symbol="NIFTY",
        kind=ContractKind.OPTION,
        expiry=expiry,
        strike=Decimal(strike),
        option_type=kind,
        open=px,
        high=px,
        low=px,
        close=px,
        settle=px,
        last=px,
        contracts_traded=contracts,
        turnover_rupees=Decimal(0),
        open_interest=oi,
        change_in_oi=change,
        underlying=None,
        lot_size=lot,
    )


def chain(  # noqa: PLR0913 - every knob a test may turn
    day: date,
    expiry: date,
    forward: float = 25_000.0,
    vol: float = 0.20,
    *,
    width: int = 2_000,
    oi: Shape = FLAT_OI,
    change: Shape = NO_CHANGE,
    contracts: int = 50_000,
) -> list[DailyContractBar]:
    years = max((expiry - day).days, 0.25) / 365
    centre = round(forward / STEP) * STEP
    out = []
    for strike in range(centre - width, centre + width + STEP, STEP):
        for kind in (OptionType.CALL, OptionType.PUT):
            value = price(kind, forward, float(strike), years, RATE, vol)
            px = max(Decimal(str(round(value, 2))), Decimal("0.05"))
            out.append(
                bar(
                    day,
                    expiry,
                    kind,
                    strike,
                    px,
                    contracts=contracts,
                    oi=oi(kind, strike),
                    change=change(kind, strike),
                )
            )
    return out


def day_bars(bars: list[DailyContractBar]) -> DayBars:
    return {option_contract(b): b for b in bars}


def without_lot(bars: list[DailyContractBar]) -> list[DailyContractBar]:
    return [replace(b, lot_size=None) for b in bars]
