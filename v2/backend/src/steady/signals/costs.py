"""Delivery charges for NSE shares (conservative; see constants)."""

from steady.constants import (
    EQ_BROKERAGE_RUPEES,
    EQ_DP_SELL_RUPEES,
    EQ_EXCHANGE_PCT,
    EQ_GST_PCT,
    EQ_SEBI_PCT,
    EQ_STAMP_BUY_PCT,
    EQ_STT_PCT,
)

PCT = 100


def order_costs(value: float, *, buy: bool) -> float:
    """Rupees for one delivery order of `value` rupees."""
    fees = value * (EQ_EXCHANGE_PCT + EQ_SEBI_PCT) / PCT + EQ_BROKERAGE_RUPEES
    taxes = value * EQ_STT_PCT / PCT
    if buy:
        taxes += value * EQ_STAMP_BUY_PCT / PCT
    else:
        fees += EQ_DP_SELL_RUPEES
    return fees * (1 + EQ_GST_PCT / PCT) + taxes
