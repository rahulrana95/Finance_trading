"""Check a Google Identity Services ID token and return the verified email."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Protocol

import jwt

JWKS_URL = "https://www.googleapis.com/oauth2/v3/certs"
ISSUERS = ("accounts.google.com", "https://accounts.google.com")


class AuthError(Exception):
    """The token was not accepted. The message is safe to log, never the token."""


class TokenVerifier(Protocol):
    """Turns a Google credential into a verified, lower-case email or raises AuthError."""

    def verify(self, credential: str) -> str: ...


def _google_keys() -> Callable[[str], Any]:
    client = jwt.PyJWKClient(JWKS_URL, cache_keys=True)
    return lambda token: client.get_signing_key_from_jwt(token).key


class GoogleTokenVerifier:
    """Verifies signature, audience, issuer, expiry and email_verified."""

    def __init__(self, client_id: str, key_for: Callable[[str], Any] | None = None) -> None:
        self._client_id = client_id
        self._key_for = key_for or _google_keys()

    def verify(self, credential: str) -> str:
        if not self._client_id:
            raise AuthError("Google sign-in is not configured")
        try:
            key = self._key_for(credential)
            claims = jwt.decode(
                credential,
                key,
                algorithms=["RS256"],
                audience=self._client_id,
                issuer=ISSUERS,
                options={"require": ["exp", "iat", "aud", "iss", "sub"]},
            )
        except jwt.PyJWTError as exc:
            raise AuthError(f"token rejected: {type(exc).__name__}") from exc
        email = claims.get("email")
        if not isinstance(email, str) or not email or claims.get("email_verified") is not True:
            raise AuthError("token has no verified email")
        return email.strip().lower()
