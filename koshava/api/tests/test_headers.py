from koshava.headers import HEADERS
from tests.support.fakes import client, settings, signed_in


def test_security_headers_on_every_response(tmp_path):
    r = client(settings(tmp_path)).get("/api/health")
    for name, value in HEADERS.items():
        assert r.headers[name] == value
    assert "frame-ancestors 'none'" in r.headers["content-security-policy"]
    assert "https://accounts.google.com/gsi/client" in r.headers["content-security-policy"]


def test_large_json_is_gzipped(tmp_path):
    r = signed_in(client(settings(tmp_path))).get("/api/algos", headers={"Accept-Encoding": "gzip"})
    assert r.headers.get("content-encoding") == "gzip"
