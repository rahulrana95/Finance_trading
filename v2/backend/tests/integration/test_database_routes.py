"""With a database, the last scan and saved prices survive a restart of the service."""

from pathlib import Path

from tests.conftest import ClientFactory
from tests.support import FakePrices, closes

LATEST = "/api/algos/drawdown-reversion/latest"


def test_the_last_scan_is_still_there_after_a_restart(make_client: ClientFactory, tmp_path: Path):
    url = f"sqlite:///{tmp_path / 'steady.db'}"
    prices = FakePrices(default=closes([100.0] * 399 + [70.0]))
    first = make_client(None, prices, database_url=url)
    assert first.post("/api/algos/drawdown-reversion").status_code == 202
    scan = first.get(LATEST).json()["screen"]
    assert len(scan["rows"]) == 501
    fetched = len(prices.calls)

    restarted = make_client(None, prices, database_url=url)
    assert restarted.get(LATEST).json()["screen"] == scan
    assert len(prices.calls) == fetched  # nothing refetched just to show it
