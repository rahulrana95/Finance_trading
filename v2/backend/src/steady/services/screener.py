"""Screens the whole stock list for deep falls and the odds that followed similar ones."""

import logging
import threading
import uuid
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from datetime import date, timedelta

from steady.clock import Clock
from steady.constants import (
    CONFIDENCE_ORDER,
    DEMERGER_DROP_PCT,
    FINANCIAL_INDUSTRY,
    MARKET_DEEP,
    MARKET_SAMPLE_DAYS,
    MARKET_SYMBOL,
    SCREEN_LEVELS_PCT,
    SCREEN_MAX_AGE_HOURS,
    SCREEN_WORKERS,
    SIGNAL_LEVEL_PCT,
    WHY_NO_DATA,
)
from steady.core.quality import Financials, Quality, judge
from steady.core.screen import (
    DipEvent,
    Odds,
    below_high_series,
    confidence,
    dip_events,
    level_reached,
    market_state,
    odds_table,
    recoveries,
    worst_day_pct,
)
from steady.core.why import (
    FallWhy,
    big_drops,
    change_pct,
    close_on,
    liquidity,
    main_cause,
    peak_index,
    sector_change,
    size_by_rank,
    yoy_pct,
)
from steady.domain import Close, Listing, MarketPoint, Screen, ScreenRow, Signal
from steady.ports import (
    FundamentalsError,
    FundamentalsSource,
    PriceSource,
    PriceSourceError,
    Store,
)
from steady.services.evidence import build_evidence

log = logging.getLogger(__name__)

NO_RESULTS = Quality(False, "", None, None, (WHY_NO_DATA,))
NO_WHY = FallWhy("", 0.0, None, None, 0, "", None, None, (), "")  # filled in once peers are known


@dataclass(frozen=True)
class ScreenInputs:
    """What a screen reads: the stock list, prices, and annual results."""

    universe: list[Listing]
    prices: PriceSource
    fundamentals: FundamentalsSource


@dataclass(frozen=True)
class ScreenState:
    running: bool
    error: str | None
    screen: Screen | None


@dataclass(frozen=True)
class StockCheck:
    """One stock's past falls, its past signals, and its row if it is in a fall today."""

    events: list[DipEvent]
    signals: list[Signal]
    row: ScreenRow | None


def _new_id() -> str:
    return uuid.uuid4().hex


def _signals(
    listing: Listing, closes: list[Close], events: list[DipEvent], market_below: dict[date, float]
) -> list[Signal]:
    prices = [c.close for c in closes]
    depths = below_high_series(prices)
    found = []
    for e in events:
        if e.level != SIGNAL_LEVEL_PCT or e.market != MARKET_DEEP:
            continue
        if worst_day_pct(prices[: e.index + 1]) >= DEMERGER_DROP_PCT:
            continue
        day = closes[e.index].day
        found.append(
            Signal(
                symbol=listing.symbol,
                name=listing.name,
                day=day.isoformat(),
                price=round(prices[e.index], 2),
                below_pct=round(depths[e.index] or 0.0, 1),
                market_below_pct=round(market_below.get(day, 0.0), 1),
                steady=False,  # set once the stock's results are known
                best=tuple(None if b is None else round(b, 1) for b in e.best),
                end_12m=None if e.end_12m is None else round(e.end_12m, 1),
                worst_12m=None if e.worst_12m is None else round(e.worst_12m, 1),
            )
        )
    return found


def check_stock(
    listing: Listing, closes: list[Close], market_below: dict[date, float]
) -> StockCheck:
    prices = [c.close for c in closes]
    states = [market_state(market_below.get(c.day, 0.0)) for c in closes]
    events = dip_events(prices, states, days=[c.day for c in closes])
    signals = _signals(listing, closes, events, market_below)
    below = below_high_series(prices)[-1]
    level = level_reached(below) if below is not None else 0.0
    if level == 0.0 or below is None:
        return StockCheck(events, signals, None)
    own = [e for e in events if e.level == SCREEN_LEVELS_PCT[0]]
    with_year = [e for e in own if e.end_12m is not None]
    traded_value, volume = liquidity(prices, [c.volume for c in closes])
    row = ScreenRow(
        symbol=listing.symbol,
        name=listing.name,
        industry=listing.industry,
        last_price=round(prices[-1], 2),
        price_as_of=closes[-1].day.isoformat(),
        year_high=round(prices[-1] / (1 - below / 100), 2),
        below_pct=round(below, 1),
        level=level,
        own_falls=len(own),
        own_higher_after_year=sum(1 for e in with_year if e.end_12m is not None and e.end_12m > 0),
        own_falls_with_year=len(with_year),
        own_recovery=recoveries((e for e in events if e.level == level), closes[-1].day),
        worst_day_pct=round(worst_day_pct(prices), 1),
        quality=NO_RESULTS,  # judged once results are fetched
        confidence="",  # set once the odds table for the whole list is known
        evidence=(),
        market_cap=None,  # set once results are known
        size="",
        traded_value=traded_value,
        volume=volume,
        why=NO_WHY,
    )
    return StockCheck(events, signals, row)


def quality_of(listing: Listing, results: Financials | None) -> Quality:
    """Lenders carry debt by design, so their debt is not judged."""
    if results is None:
        return NO_RESULTS
    return judge(results, financial=listing.industry == FINANCIAL_INDUSTRY)


@dataclass(frozen=True)
class History:
    """One symbol's days and closes, ready for lookups by date."""

    days: list[date]
    closes: list[float]
    volumes: list[float]

    @staticmethod
    def of(closes: list[Close]) -> "History":
        return History(
            [c.day for c in closes], [c.close for c in closes], [c.volume for c in closes]
        )

    def change_since(self, day: date) -> float | None:
        return change_pct(close_on(self.days, self.closes, day), self.closes[-1])


def explain(
    row: ScreenRow,
    own: History,
    market: History,
    peers: list[History],
    results: Financials | None,
) -> FallWhy:
    """Why this stock fell: against Nifty, its industry, its results and its biggest drops."""
    peak = peak_index(own.closes)
    peak_day = own.days[peak]
    sector, count = sector_change([p.change_since(peak_day) for p in peers])
    revenue = yoy_pct(results.quarter_revenue) if results else None
    profit = yoy_pct(results.quarter_profit) if results else None
    drops = big_drops(own.days, own.closes, own.volumes, peak)
    return FallWhy(
        peak_day=peak_day.isoformat(),
        peak_price=round(own.closes[peak], 2),
        nifty_pct=market.change_since(peak_day),
        sector_pct=sector,
        sector_peers=count,
        quarter=results.quarters[-1] if results and results.quarters else "",
        revenue_yoy_pct=revenue,
        profit_yoy_pct=profit,
        drops=drops,
        cause=main_cause(row.below_pct, sector, revenue, profit, drops),
    )


def market_series(closes: list[Close], depths: list[float | None]) -> tuple[MarketPoint, ...]:
    """One point a week, always ending on the latest close, for the market chart. Each point
    carries the deepest fall of its week, so a short deep fall still shows."""
    picked = list(range(len(closes) - 1, -1, -MARKET_SAMPLE_DAYS))[::-1]

    def deepest(i: int) -> float:
        return max((d or 0.0) for d in depths[max(0, i - MARKET_SAMPLE_DAYS + 1) : i + 1])

    return tuple(
        MarketPoint(closes[i].day.isoformat(), round(closes[i].close, 2), round(deepest(i), 1))
        for i in picked
    )


class ScreenerService:
    def __init__(
        self,
        inputs: ScreenInputs,
        store: Store,
        clock: Clock,
        new_id: Callable[[], str] = _new_id,
    ) -> None:
        self._universe = inputs.universe
        self._prices = inputs.prices
        self._fundamentals = inputs.fundamentals
        self._store = store
        self._clock = clock
        self._new_id = new_id
        self._lock = threading.Lock()
        self._running = False
        self._error: str | None = None

    def state(self) -> ScreenState:
        return ScreenState(self._running, self._error, self._store.latest_screen())

    def start(self) -> bool:
        """Marks a screen as running. False when one already is."""
        with self._lock:
            if self._running:
                return False
            self._running, self._error = True, None
            return True

    def execute(self) -> None:
        try:
            self._store.save_screen(self._screen())
        except Exception as error:  # the service must outlive a failed screen
            log.exception("screen failed")
            self._error = (
                str(error) if isinstance(error, PriceSourceError) else "The screen failed."
            )
        finally:
            self._running = False

    def run(self) -> ScreenState:
        if self.start():
            self.execute()
        return self.state()

    def run_if_stale(self) -> bool:
        """Runs unless a recent screen is already stored (so a restart does not refetch)."""
        latest = self._store.latest_screen()
        fresh = self._clock() - timedelta(hours=SCREEN_MAX_AGE_HOURS)
        if latest is not None and latest.created_at >= fresh:
            return False
        self.run()
        return True

    def known(self, symbol: str) -> bool:
        return symbol == MARKET_SYMBOL or any(x.symbol == symbol for x in self._universe)

    def closes(self, symbol: str) -> list[Close]:
        """Daily closes for one stock or the market. Raises PriceSourceError."""
        return self._prices.daily_closes(symbol)

    def _closes(self, listing: Listing) -> list[Close] | None:
        try:
            return self.closes(listing.symbol)
        except PriceSourceError:
            return None

    def _results(self, listing: Listing) -> Financials | None:
        try:
            return self._fundamentals.financials(listing.symbol)
        except FundamentalsError:
            return None

    def _screen(self) -> Screen:
        market = self.closes(MARKET_SYMBOL)
        depths = below_high_series([c.close for c in market])
        market_below = {c.day: d for c, d in zip(market, depths, strict=True) if d is not None}
        market_now = depths[-1] or 0.0
        with ThreadPoolExecutor(max_workers=SCREEN_WORKERS) as pool:
            priced = [
                (listing, closes)
                for listing, closes in zip(
                    self._universe, pool.map(self._closes, self._universe), strict=True
                )
                if closes
            ]
            if not priced:
                raise PriceSourceError("The price source did not answer for any stock.")
            listings = [listing for listing, _ in priced]
            results = dict(
                zip((x.symbol for x in listings), pool.map(self._results, listings), strict=True)
            )
        quality = {x.symbol: quality_of(x, results[x.symbol]) for x in listings}
        history = {x.symbol: History.of(closes) for x, closes in priced}
        caps = {
            symbol: r.shares * history[symbol].closes[-1]
            for symbol, r in results.items()
            if r and r.shares
        }
        sizes = size_by_rank(caps)
        market_history = History.of(market)
        industry = {x.symbol: x.industry for x in listings}
        checks = [
            (listing, check_stock(listing, closes, market_below)) for listing, closes in priced
        ]
        steady = {symbol for symbol, q in quality.items() if q.passes}
        every = [e for _, c in checks for e in c.events]
        steady_events = [e for listing, c in checks if listing.symbol in steady for e in c.events]
        as_of = market[-1].day
        table = odds_table(every, steady_only=False, as_of=as_of) + odds_table(
            steady_events, steady_only=True, as_of=as_of
        )
        state = market_state(market_now)
        judged = [
            replace(
                self._judge(c.row, quality[x.symbol], state, market_now, table),
                market_cap=round(caps[x.symbol], 0) if x.symbol in caps else None,
                size=sizes.get(x.symbol, ""),
                why=explain(
                    c.row,
                    history[x.symbol],
                    market_history,
                    [h for s, h in history.items() if industry[s] == x.industry and s != x.symbol],
                    results[x.symbol],
                ),
            )
            for x, c in checks
            if c.row
        ]
        judged.sort(key=lambda r: (CONFIDENCE_ORDER[r.confidence], -r.below_pct, r.symbol))
        signals = sorted(
            (replace(s, steady=s.symbol in steady) for _, c in checks for s in c.signals),
            key=lambda s: (s.day, s.symbol),
            reverse=True,
        )
        return Screen(
            id=self._new_id(),
            created_at=self._clock(),
            universe=len(self._universe),
            priced=len(priced),
            market_below_pct=round(market_now, 1),
            market=state,
            odds=tuple(table),
            rows=tuple(judged),
            signals=tuple(signals),
            market_series=market_series(market, depths),
        )

    @staticmethod
    def _judge(
        row: ScreenRow, quality: Quality, state: str, market_now: float, table: list[Odds]
    ) -> ScreenRow:
        odds = next(
            o
            for o in table
            if o.level == row.level and o.market == state and o.steady_only == quality.passes
        )
        row = replace(row, quality=quality)
        return replace(
            row,
            confidence=confidence(row.level, state, row.worst_day_pct, quality.passes),
            evidence=build_evidence(row, state, market_now, odds),
        )
