"""The agent's entry and exit policies for the v1 replay engine.

The engine still checks every AGENTS.md section 1 limit on whatever these propose; the
policies only choose among candidates. AGENTS.md section 4: actions the rules would refuse
are masked out first, using the same fill model and charges as the engine:

- max loss after fills and charges over the month's loss budget;
- estimated margin over the margin limit;
- no edge: half the max profit (the profit target) does not cover the round trip's
  spread, slippage and charges.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal

from fintrade.backtest.candidates import CandidateConfig, generate_candidates
from fintrade.backtest.data import DayBars
from fintrade.backtest.engine import EntryProposal
from fintrade.backtest.exits import RuleExitPolicy
from fintrade.backtest.trades import FillModel, OpenTrade, Ticket, close_trade, open_trade
from fintrade.core.calendar import ExpiryCalendar
from fintrade.core.instruments import Side
from fintrade.core.limits import HARD_LIMITS
from fintrade.core.rules.strategy_config import DEFAULT_EXIT

from steady.agent.conviction import Scored, market_of, score
from steady.constants import (
    AGENT_MIN_CONTRACTS,
    AGENT_TARGET_DELTAS,
    AGENT_WIDTHS,
    DAILY_TIME_EXIT,
    EXPOSURE_MARGIN_PCT,
    MIN_CONVICTION,
)

PCT = Decimal(100)
SATURDAY = 5

CANDIDATES = CandidateConfig(
    target_deltas=tuple(Decimal(d) for d in AGENT_TARGET_DELTAS),
    widths=tuple(Decimal(w) for w in AGENT_WIDTHS),
    min_contracts_traded=AGENT_MIN_CONTRACTS,
)


@dataclass
class DayNote:
    """What the policy saw and chose on one day, for the journal."""

    scored: list[Scored] = field(default_factory=list)
    masked: dict[str, int] = field(default_factory=dict)
    chosen: Scored | None = None
    reason: str = ""


OVER_BUDGET = "max loss over the month's loss budget"
OVER_MARGIN = "margin over the limit"
NO_EDGE = "profit target does not cover costs"


def margin_estimate(trade: OpenTrade) -> Decimal:
    """Rough broker margin: exposure margin on the biggest short leg's notional (only one
    side of a condor can lose) plus the max loss after fills."""
    notional = max(
        (
            leg.contract.strike * trade.lot_size * leg.lots
            for leg in trade.position.legs
            if leg.side is Side.SELL
        ),
        default=Decimal(0),
    )
    return notional * EXPOSURE_MARGIN_PCT / PCT + max(trade.max_loss, Decimal(0))


@dataclass(frozen=True)
class Priced:
    """A scored candidate as the engine would fill it today."""

    scored: Scored
    trade: OpenTrade
    margin: Decimal
    edge: Decimal  # profit at the target, after the round trip's spread and charges


def priced(scored: Scored, day: date, bars: DayBars, fills: FillModel) -> Priced:
    ticket = Ticket(0, scored.candidate.position, scored.lot_size, Decimal(0))
    trade = open_trade(ticket, day, bars, fills)
    round_trip = close_trade(trade, day, bars, fills, [])
    # the entry spread is already inside max_profit; the exit still crosses it once more
    exit_spread = -round_trip.gross_pnl / 2
    costs = trade.entry_costs + round_trip.exit_costs
    target = trade.max_profit * DEFAULT_EXIT.profit_target_pct_of_max / PCT
    return Priced(scored, trade, margin_estimate(trade), target - exit_spread - costs)


class ConvictionEntry:
    """Scores every candidate the v1 generator builds and proposes the best one that is
    at or above MIN_CONVICTION, unless the kill switch was on that day."""

    def __init__(
        self, capital: Decimal, switched_off: Callable[[date], bool], fills: FillModel
    ) -> None:
        self._budget = capital * HARD_LIMITS.max_monthly_drawdown_pct / PCT
        self._margin = capital * HARD_LIMITS.max_margin_used_pct / PCT
        self._switched_off = switched_off
        self._fills = fills
        self.notes: dict[date, DayNote] = {}

    def _mask(self, p: Priced) -> str | None:
        if p.trade.max_loss > self._budget:
            return OVER_BUDGET
        if p.margin > self._margin:
            return OVER_MARGIN
        if p.edge <= 0:
            return NO_EDGE
        return None

    def propose(self, day: date, bars: DayBars, expiry: date) -> EntryProposal | None:
        note = self.notes.setdefault(day, DayNote())
        if self._switched_off(day):
            note.reason = "kill switch on: no new trades"
            return None
        market = market_of(day, bars, expiry)
        if market is None:
            note.reason = f"no usable prices for the {expiry} expiry"
            return None
        candidates = generate_candidates(day, bars, expiry, CANDIDATES)
        everything = [priced(score(c, market), day, bars, self._fills) for c in candidates]
        allowed = []
        for p in everything:
            why = self._mask(p)
            if why is None:
                allowed.append(p)
            else:
                note.masked[why] = note.masked.get(why, 0) + 1
        note.scored = [p.scored for p in sorted(everything, key=_rank)]
        best = min(allowed, key=_rank, default=None)
        if best is None:
            note.reason = (
                "every candidate was masked: "
                + ", ".join(f"{n} {why}" for why, n in note.masked.items())
                if everything
                else "no candidate passed the liquidity and price checks"
            )
            return None
        if best.scored.score < MIN_CONVICTION:
            note.reason = f"best conviction {best.scored.score} is below {MIN_CONVICTION}"
            return None
        note.chosen = best.scored
        note.reason = f"chose conviction {best.scored.score}, profit at target ₹{best.edge:,.0f}"
        return EntryProposal(
            best.scored.candidate.position, best.scored.candidate.short_deltas, best.margin
        )


def _rank(p: Priced) -> tuple[int, Decimal]:
    return -p.scored.score, p.trade.max_loss


def next_weekday(day: date) -> date:
    following = day + timedelta(days=1)
    while following.weekday() >= SATURDAY:
        following += timedelta(days=1)
    return following


class DailyExit:
    """The v1 rule exits, plus one stricter time rule: a once-a-day run closes on the last
    run before the day-before-expiry, since it cannot be sure that day is not a holiday."""

    def __init__(self, calendar: ExpiryCalendar) -> None:
        self._calendar = calendar
        self._rules = RuleExitPolicy(calendar)

    def reasons(
        self, trade: OpenTrade, day: date, bars: DayBars, loss_limit_hit: bool
    ) -> list[str]:
        found = self._rules.reasons(trade, day, bars, loss_limit_hit)
        deadline = self._calendar.exit_deadline(trade.position.expiry).date()
        if not found and next_weekday(day) >= deadline:
            return [DAILY_TIME_EXIT]
        return found
