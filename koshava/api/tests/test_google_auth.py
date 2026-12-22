from datetime import UTC, datetime, timedelta

import jwt
import pytest

from koshava.google_auth import ISSUERS, AuthError, GoogleTokenVerifier
from tests.support.fakes import CLIENT_ID, rsa_key

KEY = rsa_key()
OTHER = rsa_key()


def credential(key=KEY, **override):
    now = datetime.now(UTC)
    claims = {
        "iss": ISSUERS[1],
        "aud": CLIENT_ID,
        "sub": "123",
        "iat": now,
        "exp": now + timedelta(minutes=10),
        "email": "Owner@Example.com",
        "email_verified": True,
    }
    claims.update(override)
    claims = {k: v for k, v in claims.items() if v is not None}
    return jwt.encode(claims, key, algorithm="RS256")


def verifier(client_id=CLIENT_ID):
    return GoogleTokenVerifier(client_id, key_for=lambda _t: KEY.public_key())


def test_valid_token_gives_lower_case_email():
    assert verifier().verify(credential()) == "owner@example.com"


def test_short_issuer_form_is_accepted():
    assert verifier().verify(credential(iss=ISSUERS[0])) == "owner@example.com"


@pytest.mark.parametrize(
    "override",
    [
        {"aud": "someone-else"},
        {"iss": "https://evil.example.com"},
        {"exp": datetime.now(UTC) - timedelta(seconds=1)},
        {"sub": None},
    ],
)
def test_wrong_claims_are_rejected(override):
    with pytest.raises(AuthError, match="token rejected"):
        verifier().verify(credential(**override))


def test_wrong_signature_is_rejected():
    with pytest.raises(AuthError, match="InvalidSignatureError"):
        verifier().verify(credential(key=OTHER))


def test_garbage_is_rejected():
    with pytest.raises(AuthError, match="token rejected"):
        verifier().verify("not-a-jwt")


@pytest.mark.parametrize(
    "override",
    [{"email_verified": False}, {"email_verified": None}, {"email": None}, {"email": ""}],
)
def test_unverified_or_missing_email_is_rejected(override):
    with pytest.raises(AuthError, match="verified email"):
        verifier().verify(credential(**override))


def test_not_configured_fails_closed():
    with pytest.raises(AuthError, match="not configured"):
        verifier(client_id="").verify(credential())


def test_default_key_source_is_googles_jwks():
    v = GoogleTokenVerifier(CLIENT_ID)
    assert callable(v._key_for)
