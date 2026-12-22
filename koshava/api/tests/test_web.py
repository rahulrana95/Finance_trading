import pytest

from koshava.web import IMMUTABLE, NO_CACHE
from tests.support.fakes import client, settings


@pytest.fixture
def site(tmp_path):
    static = tmp_path / "static"
    static.mkdir()
    (static / "index.html").write_text("<app-root></app-root>")
    (static / "main-AB12CD.js").write_text("console.log(1)")
    (static / "favicon.svg").write_text("<svg/>")
    (tmp_path / "secret.txt").write_text("nope")
    return client(settings(tmp_path, static_dir=static))


def test_root_and_app_routes_get_index(site):
    for path in ("/", "/algos", "/algos/trend-rider", "/signin"):
        r = site.get(path)
        assert r.status_code == 200
        assert "app-root" in r.text
        assert r.headers["cache-control"] == NO_CACHE


def test_hashed_assets_are_immutable(site):
    r = site.get("/main-AB12CD.js")
    assert r.headers["cache-control"] == IMMUTABLE


def test_plain_files_are_not_cached_forever(site):
    assert site.get("/favicon.svg").headers["cache-control"] == NO_CACHE


def test_api_paths_never_fall_back_to_index(site):
    assert site.get("/api").status_code == 404
    assert site.get("/api/unknown").status_code == 404


def test_path_traversal_gets_index_not_the_file(site):
    r = site.get("/..%2Fsecret.txt")
    assert "nope" not in r.text


def test_no_static_dir_means_no_pages(tmp_path):
    assert client(settings(tmp_path)).get("/").status_code == 404
