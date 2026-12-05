"""Company website from Yahoo's company profile, and its icon from Google's favicon service.

Yahoo's profile needs a session: a cookie from fc.yahoo.com, then a "crumb" token sent with
each request. The crumb is fetched once and again only after a refusal."""

from threading import Lock
from typing import Any
from urllib.parse import quote, urlparse

import httpx2 as httpx

from steady.adapters.yahoo import ticker
from steady.constants import (
    ICON_SIZE,
    ICON_URL,
    YAHOO_COOKIE_URL,
    YAHOO_CRUMB_URL,
    YAHOO_PROFILE_URL,
)
from steady.ports import LogoSourceError

UNAUTHORIZED = 401


def website_of(payload: Any) -> str | None:  # noqa: ANN401 - JSON from outside
    try:
        site = payload["quoteSummary"]["result"][0]["assetProfile"].get("website")
    except (KeyError, IndexError, TypeError) as error:
        raise LogoSourceError("Unexpected company profile") from error
    return site.strip() or None if isinstance(site, str) else None


class YahooLogos:
    def __init__(self, client: httpx.Client) -> None:
        self._client = client
        self._crumb: str | None = None
        self._lock = Lock()

    def _session(self, renew: bool) -> str:
        with self._lock:
            if self._crumb is None or renew:
                self._client.get(
                    YAHOO_COOKIE_URL
                )  # sets the session cookie; its status does not matter
                reply = self._client.get(YAHOO_CRUMB_URL)
                reply.raise_for_status()
                self._crumb = reply.text.strip()
            return self._crumb

    def website(self, symbol: str) -> str | None:
        try:
            for renew in (False, True):
                params = {"modules": "assetProfile", "crumb": self._session(renew)}
                reply = self._client.get(
                    YAHOO_PROFILE_URL.format(quote(ticker(symbol))), params=params
                )
                if reply.status_code != UNAUTHORIZED:
                    break
            reply.raise_for_status()
            return website_of(reply.json())
        except (httpx.HTTPError, ValueError) as error:
            raise LogoSourceError(f"No company profile for {symbol}") from error

    def icon(self, website: str) -> tuple[bytes, str] | None:
        domain = urlparse(website if "//" in website else f"//{website}").netloc
        try:
            reply = self._client.get(
                ICON_URL, params={"domain": domain, "sz": ICON_SIZE}, follow_redirects=True
            )
        except httpx.HTTPError as error:
            raise LogoSourceError(f"No icon for {domain}") from error
        kind = reply.headers.get("content-type", "")
        if reply.status_code != httpx.codes.OK or not kind.startswith("image/"):
            return None
        return reply.content, kind
