from datetime import timedelta

import pytest

from koshava import session as s
from koshava.constants import SESSION_HARD_LIMIT, SESSION_IDLE, SESSION_RENEW
from tests.support.fakes import T0

SIGNER = s.SessionSigner(b"k" * 40)


def token(started=T0, renewed=T0, email="a@x.com", signer=SIGNER):
    return signer.issue(s.Session(email, started, renewed))


def test_round_trip_keeps_email_and_times():
    got = SIGNER.read(token(), T0)
    assert got == s.Session("a@x.com", T0, T0)


def test_empty_secret_is_refused():
    with pytest.raises(ValueError, match="empty"):
        s.SessionSigner(b"")


@pytest.mark.parametrize(
    "bad",
    ["", "nodot", ".sig", "body.", "a.b", "e30.xx"],
)
def test_damaged_tokens_are_rejected(bad):
    assert SIGNER.read(bad, T0) is None


def test_token_from_another_key_is_rejected():
    other = s.SessionSigner(b"z" * 40)
    assert SIGNER.read(token(signer=other), T0) is None


def test_tampered_body_is_rejected():
    body, sig = token().split(".")
    assert SIGNER.read(body[:-2] + "AA." + sig, T0) is None


@pytest.mark.parametrize(
    "payload",
    [b"not json", b'{"e":"a"}', b'{"e":"a","s":"x","r":1}', b"[1,2]"],
)
def test_signed_but_malformed_payload_is_rejected(payload):
    body = s._b64(payload)
    assert SIGNER.read(f"{body}.{SIGNER._sign(body)}", T0) is None


def test_bad_base64_is_rejected():
    body = "a"  # one char: invalid base64 length
    assert SIGNER.read(f"{body}.{SIGNER._sign(body)}", T0) is None


def test_idle_limit_edge():
    t = token()
    assert SIGNER.read(t, T0 + SESSION_IDLE) is not None
    assert SIGNER.read(t, T0 + SESSION_IDLE + timedelta(seconds=1)) is None


def test_hard_limit_even_when_renewed():
    renewed = T0 + SESSION_HARD_LIMIT
    t = token(started=T0, renewed=renewed)
    assert SIGNER.read(t, renewed) is not None
    assert SIGNER.read(t, renewed + timedelta(seconds=1)) is None


def test_future_or_inconsistent_times_are_rejected():
    assert SIGNER.read(token(renewed=T0 + timedelta(hours=1)), T0) is None
    assert SIGNER.read(token(renewed=T0 + timedelta(minutes=4)), T0) is not None
    assert SIGNER.read(token(started=T0, renewed=T0 - timedelta(days=1)), T0) is None


def test_renew_only_after_the_renew_window():
    sess = s.start("a@x.com", T0)
    assert s.renew(sess, T0 + SESSION_RENEW - timedelta(seconds=1)) is None
    later = T0 + SESSION_RENEW
    assert s.renew(sess, later) == s.Session("a@x.com", T0, later)


def test_daily_use_keeps_the_session_alive_for_months():
    """QA: open the app once every 29 days; the session survives until the hard limit."""
    sess = s.start("a@x.com", T0)
    now = T0
    for _ in range(6):
        now += timedelta(days=29)
        if now - T0 > SESSION_HARD_LIMIT:
            break
        assert SIGNER.read(SIGNER.issue(sess), now) is not None
        sess = s.renew(sess, now) or sess
    assert SIGNER.read(SIGNER.issue(sess), T0 + SESSION_HARD_LIMIT + timedelta(days=1)) is None
