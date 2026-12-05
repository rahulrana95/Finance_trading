"""Response shapes for the API."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class Health(BaseModel):
    status: str
    service: str
    version: str
    time: datetime


class CamelModel(BaseModel):
    """Sends camelCase field names, which is what the interface expects."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class FinYearOut(CamelModel):
    period: str
    revenue: float | None
    net_profit: float | None


class BusinessOut(CamelModel):
    durability: str
    ai_impact: str
    watch: str
    revenue_label: str


class ScoresOut(CamelModel):
    stability: int
    financial: int
    data_quality: int
    evidence: int


class StockOut(CamelModel):
    symbol: str
    name: str
    industry: str
    status: str
    last_price: float
    price_as_of: str
    price_source: str
    reference_high: float
    below_high_pct: float
    zone: int
    lot_size: int | None
    is_lender: bool
    falls10: int
    recovered12m_pct: float = Field(alias="recovered12mPct")
    longest_recovery_days: int
    max_drawdown_pct: float
    history_years: float
    financials: list[FinYearOut]
    debt_to_equity: float | None
    promoter_pledge_pct: float | None
    business: BusinessOut
    scores: ScoresOut
    needs: list[str]
    history: list[float]


class RunStepOut(CamelModel):
    seq: int
    at: datetime
    subject: str
    level: str
    message: str


class RunOut(CamelModel):
    id: str
    kind: str
    status: str
    started_at: datetime
    finished_at: datetime | None
    summary: str
    steps: list[RunStepOut]


class RunRequest(BaseModel):
    kind: Literal["on_demand", "dry_run"] = "on_demand"


class PlanStepOut(CamelModel):
    step: int
    level_pct: float
    level_price: float
    amount: int
    instrument: str
    quantity: int
    reached: bool
    filled: bool


class IdeaOut(CamelModel):
    id: str
    symbol: str
    name: str
    zone: int
    instrument_type: str
    steps: list[PlanStepOut]
    target_price: float
    hard_exit_price: float
    evidence_score: int
    reasons: list[str]
    risks: list[str]
    futures_note: str
    status: str
    created_at: datetime


class ChanceOut(CamelModel):
    target_pct: float
    months: int
    hits: int
    total: int
    pct: float
    low: float
    high: float


class RecoveryOut(CamelModel):
    years: int
    times: int
    back: int
    avg_months: float | None
    fastest_months: float | None
    slowest_months: float | None
    rose_20_pct: float | None = Field(alias="rose20Pct")
    with_year: int


class OddsOut(CamelModel):
    level: float
    market: str
    steady_only: bool
    events: int
    events_12m: int = Field(alias="eventsWithYear")
    higher_12m_pct: float = Field(alias="higherAfter12mPct")
    fell_further_12m_pct: float = Field(alias="fellFurtherPct")
    chances: list[ChanceOut]
    recovery: list[RecoveryOut]


class SignalOut(CamelModel):
    symbol: str
    name: str
    day: str
    price: float
    below_pct: float
    market_below_pct: float
    steady: bool
    best: list[float | None]
    end_12m: float | None = Field(alias="end12m")
    worst_12m: float | None = Field(alias="worst12m")


class PointOut(CamelModel):
    day: str
    close: float
    below_pct: float


class CloseOut(CamelModel):
    day: str
    close: float
    volume: float = 0.0


class QualityOut(CamelModel):
    passes: bool
    years: str
    revenue_growth_pct: float | None
    profit_growth_pct: float | None
    reasons: list[str]


class EvidenceOut(CamelModel):
    label: str
    met: bool
    detail: str


class DropOut(CamelModel):
    day: str
    pct: float
    volume_times: float | None


class FallWhyOut(CamelModel):
    peak_day: str
    peak_price: float
    nifty_pct: float | None
    sector_pct: float | None
    sector_peers: int
    quarter: str
    revenue_yoy_pct: float | None
    profit_yoy_pct: float | None
    drops: list[DropOut]
    cause: str


class ScreenRowOut(CamelModel):
    symbol: str
    name: str
    industry: str
    last_price: float
    price_as_of: str
    year_high: float
    below_pct: float
    level: float
    own_falls: int
    own_higher_after_year: int
    own_falls_with_year: int
    own_recovery: list[RecoveryOut]
    worst_day_pct: float
    quality: QualityOut
    confidence: str
    evidence: list[EvidenceOut]
    market_cap: float | None
    size: str
    traded_value: float
    volume: float
    why: FallWhyOut


class ScreenOut(CamelModel):
    id: str
    created_at: datetime
    universe: int
    priced: int
    market_below_pct: float
    market: str
    odds: list[OddsOut]
    rows: list[ScreenRowOut]
    signals: list[SignalOut]
    market_series: list[PointOut]


class ScreenStateOut(CamelModel):
    running: bool
    error: str | None
    screen: ScreenOut | None


class MemberOut(CamelModel):
    symbol: str
    company: str
    industry: str
    isin: str
    lot: int | None = None


class IndexOut(CamelModel):
    name: str
    group: str
    fetched_at: datetime
    members: list[MemberOut]
