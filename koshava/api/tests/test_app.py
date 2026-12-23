import threading
import time

from fastapi.testclient import TestClient

from koshava.app import create_app
from tests.support.fakes import Clock, FakeSignals, FakeVerifier, settings


def test_start_up_warms_every_algo_off_the_request_path(tmp_path):
    sig = FakeSignals()
    app = create_app(settings(tmp_path), verifier=FakeVerifier(), signals=sig, clock=Clock())
    with TestClient(app):
        deadline = time.monotonic() + 5
        while len(sig.calls) < 5 and time.monotonic() < deadline:
            time.sleep(0.01)
    assert len(sig.calls) == 6
    assert not [t for t in threading.enumerate() if t.name == "warm-decisions" and t.is_alive()]


def test_real_parts_are_used_by_default(tmp_path):
    app = create_app(settings(tmp_path), warm=False)
    with TestClient(app) as c:
        assert c.get("/api/health").status_code == 200
