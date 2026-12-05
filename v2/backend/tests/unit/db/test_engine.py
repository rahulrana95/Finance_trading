"""Database addresses and connections."""

from datetime import UTC, datetime

import pytest

from steady.db.engine import make_engine, normalise_url
from steady.db.models import UtcDateTime


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        ("postgres://u:p@h:5432/d", "postgresql+psycopg://u:p@h:5432/d"),
        ("postgresql://u:p@h:5432/d", "postgresql+psycopg://u:p@h:5432/d"),
        ("postgresql+psycopg://u:p@h/d", "postgresql+psycopg://u:p@h/d"),
        ("sqlite://", "sqlite://"),
    ],
)
def test_the_driver_is_named(given: str, expected: str):
    assert normalise_url(given) == expected


def test_a_postgres_engine_is_built_without_connecting():
    engine = make_engine("postgres://u:p@localhost:1/d")
    assert (engine.dialect.name, engine.driver) == ("postgresql", "psycopg")
    assert "p" not in repr(engine.url).split("@")[0].split(":")[-1]  # password is masked


def test_a_test_engine_shares_one_connection():
    engine = make_engine("sqlite://")
    with engine.connect() as one, engine.connect() as two:
        assert one.connection.dbapi_connection is two.connection.dbapi_connection
    engine.dispose()


def test_a_file_test_database_gives_each_user_its_own_connection(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'x.db'}")
    with engine.connect() as one, engine.connect() as two:
        assert one.connection.dbapi_connection is not two.connection.dbapi_connection
    engine.dispose()


def test_times_always_come_back_with_their_zone():
    kind = UtcDateTime()
    naive = datetime(2026, 12, 5, 10, 0, tzinfo=UTC).replace(tzinfo=None)
    assert kind.process_result_value(naive, None) == naive.replace(tzinfo=UTC)  # type: ignore[arg-type]
    aware = datetime(2026, 12, 5, 10, 0, tzinfo=UTC)
    assert kind.process_result_value(aware, None) is aware  # type: ignore[arg-type]
    assert kind.process_result_value(None, None) is None  # type: ignore[arg-type]
