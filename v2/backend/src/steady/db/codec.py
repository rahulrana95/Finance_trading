"""Turns screens, prices and results into table rows and back."""

from dataclasses import asdict
from datetime import date, datetime
from typing import Any

from steady.constants import STORED_CLOSE_FIELDS
from steady.core.quality import Financials, Quality
from steady.core.screen import Chance, Odds, Recovery
from steady.core.why import Drop, FallWhy
from steady.db.models import ScreenRecord
from steady.domain import (
    Close,
    Evidence,
    IndexList,
    IndexMember,
    MarketPoint,
    Screen,
    ScreenRow,
    Signal,
    StoredPrices,
)


def screen_values(screen: Screen) -> dict[str, Any]:
    body = asdict(screen)
    return {"id": body.pop("id"), "created_at": body.pop("created_at"), "body": body}


def to_screen(row: ScreenRecord) -> Screen:
    body = dict(row.body)
    odds = tuple(
        Odds(
            **{
                **o,
                "chances": tuple(Chance(**c) for c in o["chances"]),
                "recovery": tuple(Recovery(**r) for r in o["recovery"]),
            }
        )
        for o in body.pop("odds")
    )
    signals = tuple(Signal(**{**x, "best": tuple(x["best"])}) for x in body.pop("signals"))
    series = tuple(MarketPoint(**p) for p in body.pop("market_series"))
    rows = tuple(
        ScreenRow(
            **{
                **r,
                "evidence": tuple(Evidence(**e) for e in r["evidence"]),
                "own_recovery": tuple(Recovery(**x) for x in r["own_recovery"]),
                "why": FallWhy(
                    **{**r["why"], "drops": tuple(Drop(**d) for d in r["why"]["drops"])}
                ),
                "quality": Quality(**{**r["quality"], "reasons": tuple(r["quality"]["reasons"])}),
            }
        )
        for r in body.pop("rows")
    )
    return Screen(
        id=row.id,
        created_at=row.created_at,
        odds=odds,
        rows=rows,
        signals=signals,
        market_series=series,
        **body,
    )


def closes_values(prices: StoredPrices) -> list[list[Any]]:
    return [[c.day.isoformat(), c.close, c.volume] for c in prices.closes]


def to_prices(closes: list[list[Any]], fetched_at: datetime) -> StoredPrices | None:
    """None for prices saved by an older version without volume, so they are fetched again."""
    if any(len(c) < STORED_CLOSE_FIELDS for c in closes):
        return None
    return StoredPrices(
        tuple(Close(date.fromisoformat(d), float(v), float(n)) for d, v, n in closes), fetched_at
    )


def financials_values(f: Financials) -> dict[str, Any]:
    return asdict(f)


def to_financials(body: dict[str, Any]) -> Financials | None:
    """None for results saved by an older version without quarters, so they are fetched again."""
    if "quarters" not in body:
        return None
    tuples = {k: tuple(v) for k, v in body.items() if isinstance(v, list)}
    return Financials(**{**body, **tuples})


def members_values(index: IndexList) -> list[list[str | int | None]]:
    return [[m.symbol, m.company, m.industry, m.isin, m.lot] for m in index.members]


def to_index(name: str, group: str, fetched_at: datetime, members: list[list[Any]]) -> IndexList:
    """Lists saved before lot sizes existed have four fields; the lot is then None."""
    return IndexList(name, group, tuple(IndexMember(*m) for m in members), fetched_at)
