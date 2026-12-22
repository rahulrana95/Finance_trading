import importlib

import koshava.main


def test_main_builds_the_app(monkeypatch):
    monkeypatch.setenv("KOSHAVA_GOOGLE_CLIENT_ID", "x")
    importlib.reload(koshava.main)
    assert koshava.main.app.title == "Koshava"
