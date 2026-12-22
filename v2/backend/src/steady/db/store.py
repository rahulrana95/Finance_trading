"""Screens, saved prices and annual results kept in the database. Same shape as the
in-memory store."""

from datetime import datetime

from fintrade.core.limits import HARD_LIMITS
from sqlalchemy import Engine, delete, select
from sqlalchemy.orm import Session

from steady.core.quality import Financials
from steady.db.codec import (
    bar_values,
    closes_values,
    financials_values,
    members_values,
    screen_values,
    to_bar,
    to_financials,
    to_index,
    to_prices,
    to_screen,
)
from steady.db.models import (
    AgentEventRecord,
    ChartSnapshotRecord,
    FundamentalsRecord,
    IndexRecord,
    LogoRecord,
    OptionDayRecord,
    PriceHistory,
    ScreenRecord,
)
from steady.domain import (
    AgentEvent,
    ChartSnapshot,
    IndexList,
    Logo,
    OptionDay,
    Screen,
    StoredPrices,
)


class SqlStore:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def save_screen(self, screen: Screen) -> None:
        with Session(self._engine) as session, session.begin():
            session.add(ScreenRecord(**screen_values(screen)))

    def latest_screen(self) -> Screen | None:
        query = select(ScreenRecord).order_by(ScreenRecord.seq.desc()).limit(1)
        with Session(self._engine) as session:
            row = session.scalars(query).first()
            try:
                return to_screen(row) if row else None
            except (TypeError, KeyError):  # stored by an older version with other fields
                return None

    def stored_prices(self, symbol: str) -> StoredPrices | None:
        with Session(self._engine) as session:
            row = session.get(PriceHistory, symbol)
            return to_prices(row.closes, row.fetched_at) if row else None

    def save_prices(self, symbol: str, prices: StoredPrices) -> None:
        with Session(self._engine) as session, session.begin():
            session.merge(
                PriceHistory(
                    symbol=symbol, fetched_at=prices.fetched_at, closes=closes_values(prices)
                )
            )

    def stored_financials(self, symbol: str) -> tuple[Financials, datetime] | None:
        with Session(self._engine) as session:
            row = session.get(FundamentalsRecord, symbol)
            found = to_financials(row.body) if row else None
            return (found, row.fetched_at) if row and found else None

    def save_financials(self, symbol: str, financials: Financials, fetched_at: datetime) -> None:
        with Session(self._engine) as session, session.begin():
            session.merge(
                FundamentalsRecord(
                    symbol=symbol, fetched_at=fetched_at, body=financials_values(financials)
                )
            )

    def stored_indices(self) -> list[IndexList]:
        with Session(self._engine) as session:
            rows = session.scalars(select(IndexRecord)).all()
            return [to_index(r.name, r.group_name, r.fetched_at, r.members) for r in rows]

    def save_index(self, index: IndexList) -> None:
        with Session(self._engine) as session, session.begin():
            session.merge(
                IndexRecord(
                    name=index.name,
                    group_name=index.group,
                    fetched_at=index.fetched_at,
                    members=members_values(index),
                )
            )

    def stored_logo(self, symbol: str) -> Logo | None:
        with Session(self._engine) as session:
            row = session.get(LogoRecord, symbol)
            return Logo(row.website, row.image, row.content_type, row.fetched_at) if row else None

    def save_logo(self, symbol: str, logo: Logo) -> None:
        with Session(self._engine) as session, session.begin():
            session.merge(
                LogoRecord(
                    symbol=symbol,
                    website=logo.website,
                    image=logo.image,
                    content_type=logo.content_type,
                    fetched_at=logo.fetched_at,
                )
            )

    def stored_option_days(self) -> list[OptionDay]:
        with Session(self._engine) as session:
            rows = session.scalars(select(OptionDayRecord).order_by(OptionDayRecord.day)).all()
            return [
                OptionDay(
                    r.day,
                    tuple(to_bar(r.day, HARD_LIMITS.underlying, v) for v in r.bars),
                    r.holiday,
                    r.fetched_at,
                )
                for r in rows
            ]

    def save_option_day(self, option_day: OptionDay) -> None:
        with Session(self._engine) as session, session.begin():
            session.merge(
                OptionDayRecord(
                    day=option_day.day,
                    holiday=option_day.holiday,
                    fetched_at=option_day.fetched_at,
                    bars=[bar_values(b) for b in option_day.bars],
                )
            )

    def agent_events(self, kind: str) -> list[AgentEvent]:
        query = select(AgentEventRecord).where(AgentEventRecord.kind == kind)
        with Session(self._engine) as session:
            rows = session.scalars(query.order_by(AgentEventRecord.seq)).all()
            return [AgentEvent(r.at, r.kind, r.body) for r in rows]

    def append_agent_event(self, event: AgentEvent) -> None:
        with Session(self._engine) as session, session.begin():
            session.add(AgentEventRecord(at=event.at, kind=event.kind, body=event.body))

    def save_chart_snapshot(self, snapshot: ChartSnapshot) -> ChartSnapshot:
        record = ChartSnapshotRecord(
            created_at=snapshot.created_at,
            name=snapshot.name,
            symbol=snapshot.symbol,
            interval=snapshot.interval,
            note=snapshot.note,
            body=snapshot.body,
        )
        with Session(self._engine) as session, session.begin():
            session.add(record)
            session.flush()
            return _snapshot(record)

    def chart_snapshots(self) -> list[ChartSnapshot]:
        query = select(ChartSnapshotRecord).order_by(ChartSnapshotRecord.id.desc())
        with Session(self._engine) as session:
            return [_snapshot(r) for r in session.scalars(query).all()]

    def delete_chart_snapshot(self, snapshot_id: int) -> bool:
        query = delete(ChartSnapshotRecord).where(ChartSnapshotRecord.id == snapshot_id)
        with Session(self._engine) as session, session.begin():
            return bool(session.execute(query).rowcount)  # type: ignore[attr-defined]

    def close(self) -> None:
        self._engine.dispose()


def _snapshot(r: ChartSnapshotRecord) -> ChartSnapshot:
    return ChartSnapshot(r.id, r.created_at, r.name, r.symbol, r.interval, r.note, r.body)
