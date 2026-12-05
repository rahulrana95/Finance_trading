"""Company website from Yahoo's profile (with its session token) and the icon from Google."""

from typing import Any

import httpx2 as httpx
import pytest

from steady.adapters.yahoo_logos import YahooLogos, website_of
from steady.ports import LogoSourceError


def profile(site: Any) -> dict[str, Any]:
    return {"quoteSummary": {"result": [{"assetProfile": {"website": site}}]}}


def test_reads_the_website_and_treats_blank_or_missing_as_none():
    assert website_of(profile(" https://www.kpit.com ")) == "https://www.kpit.com"
    assert website_of(profile("")) is None
    assert website_of(profile(None)) is None
    assert website_of({"quoteSummary": {"result": [{"assetProfile": {}}]}}) is None


@pytest.mark.parametrize(
    "payload", [{}, {"quoteSummary": {"result": []}}, {"quoteSummary": {"result": None}}]
)
def test_an_unexpected_profile_is_an_error(payload: dict[str, Any]):
    with pytest.raises(LogoSourceError):
        website_of(payload)


class Yahoo:
    """Answers like Yahoo: a crumb, then profiles; can refuse the first crumb once."""

    def __init__(self, refuse_first: bool = False, profile_status: int = 200) -> None:
        self.seen: list[str] = []
        self.crumbs = 0
        self.refuse_first = refuse_first
        self.profile_status = profile_status

    def __call__(self, request: httpx.Request) -> httpx.Response:  # noqa: PLR0911
        url = str(request.url)
        self.seen.append(url)
        if "fc.yahoo.com" in url:
            return httpx.Response(404)
        if "getcrumb" in url:
            self.crumbs += 1
            return httpx.Response(200, text=f"crumb{self.crumbs}\n")
        if "quoteSummary" in url:
            if self.refuse_first and "crumb=crumb1" in url:
                return httpx.Response(401, json={"error": "Invalid Crumb"})
            if self.profile_status != 200:
                return httpx.Response(self.profile_status)
            return httpx.Response(200, json=profile("https://www.kpit.com"))
        if "favicons" in url and "noicon" in url:
            return httpx.Response(404, content=b"globe", headers={"content-type": "image/png"})
        if "favicons" in url and "html" in url:
            return httpx.Response(200, text="<html/>", headers={"content-type": "text/html"})
        if "favicons" in url:
            return httpx.Response(200, content=b"PNG", headers={"content-type": "image/png"})
        raise AssertionError(url)


def logos(handler: Yahoo) -> YahooLogos:
    return YahooLogos(httpx.Client(transport=httpx.MockTransport(handler)))


def test_gets_a_crumb_once_and_asks_for_the_nse_symbol():
    yahoo = Yahoo()
    source = logos(yahoo)
    assert source.website("KPITTECH") == "https://www.kpit.com"
    assert source.website("M&M") == "https://www.kpit.com"
    assert yahoo.crumbs == 1
    asked = [u for u in yahoo.seen if "quoteSummary" in u]
    assert "quoteSummary/KPITTECH.NS?modules=assetProfile&crumb=crumb1" in asked[0]
    assert "M%26M.NS" in asked[1]


def test_renews_a_refused_crumb_once():
    yahoo = Yahoo(refuse_first=True)
    assert logos(yahoo).website("KPITTECH") == "https://www.kpit.com"
    assert yahoo.crumbs == 2


@pytest.mark.parametrize("status", [404, 500])
def test_a_failed_profile_is_an_error(status: int):
    with pytest.raises(LogoSourceError, match="KPITTECH"):
        logos(Yahoo(profile_status=status)).website("KPITTECH")


def test_a_profile_that_is_not_json_is_an_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, text="crumb" if "getcrumb" in str(request.url) else "not json")

    with pytest.raises(LogoSourceError):
        YahooLogos(httpx.Client(transport=httpx.MockTransport(handler))).website("X")


def test_fetches_a_64px_icon_for_the_site_domain_and_rejects_non_images():
    yahoo = Yahoo()
    source = logos(yahoo)
    assert source.icon("https://www.kpit.com/about") == (b"PNG", "image/png")
    assert "domain=www.kpit.com&sz=64" in yahoo.seen[-1]
    assert source.icon("www.kpit.com") == (b"PNG", "image/png")
    assert "domain=www.kpit.com&" in yahoo.seen[-1]
    assert source.icon("https://noicon.example") is None
    assert source.icon("https://html.example") is None


def test_an_icon_network_failure_is_an_error():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("down")

    with pytest.raises(LogoSourceError, match=r"www\.kpit\.com"):
        YahooLogos(httpx.Client(transport=httpx.MockTransport(handler))).icon(
            "https://www.kpit.com"
        )


def test_a_crumb_refused_twice_is_an_error():
    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        return httpx.Response(200, text="c") if "getcrumb" in url else httpx.Response(401)

    with pytest.raises(LogoSourceError):
        YahooLogos(httpx.Client(transport=httpx.MockTransport(handler))).website("X")
