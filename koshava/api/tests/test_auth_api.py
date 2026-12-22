from datetime import timedelta

from pydantic import SecretStr

from koshava.constants import CSRF_HEADER, SESSION_IDLE, SESSION_RENEW
from koshava.session import COOKIE
from tests.support.fakes import CSRF, OWNER, Clock, client, settings, signed_in


def test_sign_in_sets_a_hardened_cookie_and_returns_me():
    c = client(settings())
    r = c.post("/api/auth/google", json={"credential": f"good:{OWNER}"}, headers=CSRF)
    assert r.status_code == 200
    assert r.json() == {"email": OWNER, "mode": "paper"}
    cookie = r.headers["set-cookie"]
    assert f"{COOKIE}=" in cookie
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie
    assert f"Max-Age={int(SESSION_IDLE.total_seconds())}" in cookie


def test_secure_flag_follows_settings():
    c = client(settings(cookie_secure=True))
    r = c.post("/api/auth/google", json={"credential": f"good:{OWNER}"}, headers=CSRF)
    assert "Secure" in r.headers["set-cookie"]


def test_invited_check_is_case_insensitive():
    signed_in(client(settings()), "second@example.com")


def test_not_invited_is_403():
    c = client(settings())
    r = c.post("/api/auth/google", json={"credential": "good:stranger@x.com"}, headers=CSRF)
    assert r.status_code == 403
    assert COOKIE not in r.headers.get("set-cookie", "")


def test_bad_token_is_401():
    r = client(settings()).post("/api/auth/google", json={"credential": "forged"}, headers=CSRF)
    assert r.status_code == 401


def test_missing_csrf_header_is_403():
    c = client(settings())
    r = c.post("/api/auth/google", json={"credential": f"good:{OWNER}"})
    assert r.status_code == 403
    assert CSRF_HEADER in r.json()["detail"]
    r = c.post("/api/auth/google", json={"credential": f"good:{OWNER}"}, headers={CSRF_HEADER: "0"})
    assert r.status_code == 403


def test_no_secret_means_sign_in_is_off():
    c = client(settings(session_secret=SecretStr("short")))
    r = c.post("/api/auth/google", json={"credential": f"good:{OWNER}"}, headers=CSRF)
    assert r.status_code == 503
    assert c.get("/api/me").status_code == 503


def test_me_needs_a_session():
    c = client(settings())
    assert c.get("/api/me").status_code == 401
    c.cookies.set(COOKIE, "forged.value")
    assert c.get("/api/me").status_code == 401


def test_me_after_sign_in():
    c = signed_in(client(settings()))
    assert c.get("/api/me").json() == {"email": OWNER, "mode": "paper"}


def test_removed_from_invite_list_loses_access():
    clock = Clock()
    c = signed_in(client(settings(), clock=clock))
    blocked = client(settings(allowed_emails="someone@else.com"), clock=clock)
    blocked.cookies = c.cookies
    assert blocked.get("/api/me").status_code == 401


def test_cookie_is_renewed_after_the_renew_window_only():
    clock = Clock()
    c = signed_in(client(settings(), clock=clock))
    clock.advance(SESSION_RENEW - timedelta(minutes=1))
    assert "set-cookie" not in c.get("/api/me").headers
    clock.advance(timedelta(minutes=2))
    assert f"{COOKIE}=" in c.get("/api/me").headers["set-cookie"]


def test_sliding_session_qa():
    """Use the app every 25 days: still signed in after 75 days. Stop for 31 days: signed out."""
    clock = Clock()
    c = signed_in(client(settings(), clock=clock))
    for _ in range(3):
        clock.advance(timedelta(days=25))
        assert c.get("/api/me").status_code == 200
    clock.advance(timedelta(days=31))
    assert c.get("/api/me").status_code == 401


def test_logout_clears_the_cookie():
    c = signed_in(client(settings()))
    r = c.post("/api/auth/logout", headers=CSRF)
    assert r.status_code == 204
    assert f'{COOKIE}=""' in r.headers["set-cookie"]
    assert c.get("/api/me").status_code == 401


def test_logout_needs_the_csrf_header():
    assert client(settings()).post("/api/auth/logout").status_code == 403
