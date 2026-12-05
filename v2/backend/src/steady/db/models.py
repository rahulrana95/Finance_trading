"""Database tables. A change here needs a new migration in db/migrations/versions.

The runs and ideas tables from migration 0001 are no longer used; they are left in place
so no stored data is deleted."""

from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import JSON, Boolean, Date, DateTime, Integer, LargeBinary, String
from sqlalchemy.engine import Dialect
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import TypeDecorator


class UtcDateTime(TypeDecorator[datetime]):
    """Always hands back a time with its zone, whatever the database keeps."""

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_result_value(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        if value is not None and value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value


class Base(DeclarativeBase):
    pass


class ScreenRecord(Base):
    __tablename__ = "screens"

    seq: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id: Mapped[str] = mapped_column(String(32), unique=True)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
    body: Mapped[dict[str, Any]] = mapped_column(JSON)  # market state, odds table and rows


class PriceHistory(Base):
    """Daily closes per symbol, so a screen does not refetch years of prices every time."""

    __tablename__ = "price_history"

    symbol: Mapped[str] = mapped_column(String(32), primary_key=True)
    fetched_at: Mapped[datetime] = mapped_column(UtcDateTime)
    closes: Mapped[list[list[Any]]] = mapped_column(JSON)  # [["2026-12-04", 1234.5], ...]


class FundamentalsRecord(Base):
    __tablename__ = "fundamentals"

    symbol: Mapped[str] = mapped_column(String(32), primary_key=True)
    fetched_at: Mapped[datetime] = mapped_column(UtcDateTime)
    body: Mapped[dict[str, Any]] = mapped_column(JSON)


class IndexRecord(Base):
    """One NSE index and its member list."""

    __tablename__ = "index_lists"

    name: Mapped[str] = mapped_column(String(64), primary_key=True)
    group_name: Mapped[str] = mapped_column(String(32))
    fetched_at: Mapped[datetime] = mapped_column(UtcDateTime)
    members: Mapped[list[list[str]]] = mapped_column(JSON)  # [[symbol, company, industry, isin]]


class LogoRecord(Base):
    """A company's website and icon; empty when none was found (tried again later)."""

    __tablename__ = "company_logos"

    symbol: Mapped[str] = mapped_column(String(32), primary_key=True)
    website: Mapped[str | None] = mapped_column(String(255), nullable=True)
    image: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    content_type: Mapped[str] = mapped_column(String(64))
    fetched_at: Mapped[datetime] = mapped_column(UtcDateTime)


class OptionDayRecord(Base):
    """Nifty option bars for one trading day from NSE's F&O file; none on a holiday."""

    __tablename__ = "option_days"

    day: Mapped[date] = mapped_column(Date, primary_key=True)
    holiday: Mapped[bool] = mapped_column(Boolean)
    fetched_at: Mapped[datetime] = mapped_column(UtcDateTime)
    bars: Mapped[list[list[Any]]] = mapped_column(JSON)  # codec.bar_values per contract


class AgentEventRecord(Base):
    """The options agent's journal. Append-only: rows are never changed or deleted."""

    __tablename__ = "agent_events"

    seq: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    at: Mapped[datetime] = mapped_column(UtcDateTime)
    kind: Mapped[str] = mapped_column(String(32), index=True)
    body: Mapped[dict[str, Any]] = mapped_column(JSON)


class ChartSnapshotRecord(Base):
    """A period recorded from a chart: its bars and indicator values, as the owner saved them."""

    __tablename__ = "chart_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
    name: Mapped[str] = mapped_column(String(80))
    symbol: Mapped[str] = mapped_column(String(32), index=True)
    interval: Mapped[str] = mapped_column(String(8))
    note: Mapped[str] = mapped_column(String(1000))
    body: Mapped[dict[str, Any]] = mapped_column(JSON)
