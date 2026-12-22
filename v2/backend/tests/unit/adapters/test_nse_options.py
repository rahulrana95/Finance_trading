"""NSE's daily F&O file: Nifty options within the horizon, holidays, and failures."""

import io
import zipfile
from datetime import UTC, date, datetime
from decimal import Decimal

import httpx
import pytest

from steady.adapters.nse_options import NseOptionDays, new_nse_client
from steady.ports import OptionDataError

NOW = datetime(2026, 12, 7, 14, 0, tzinfo=UTC)
DAY = date(2026, 12, 7)
HEADER = (
    "TradDt,FinInstrmTp,TckrSymb,XpryDt,StrkPric,OptnTp,OpnPric,HghPric,LwPric,ClsPric,"
    "LastPric,SttlmPric,UndrlygPric,TtlTradgVol,TtlTrfVal,OpnIntrst,ChngInOpnIntrst,NewBrdLotQty"
)


def row(kind: str, symbol: str, expiry: str, strike: str = "25000", option: str = "PE") -> str:
    return (
        f"2026-12-07,{kind},{symbol},{expiry},{strike},{option},10,12,9,11,11,11.5,25100,"
        "5000,100000,650000,13000,65"
    )


def zipped(*rows: str) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("fo.csv", "\n".join((HEADER, *rows)) + "\n")
    return buffer.getvalue()


def source(handler) -> NseOptionDays:
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return NseOptionDays(client, lambda: NOW, sleep=lambda _: None)


def test_keeps_nifty_options_up_to_the_horizon():
    content = zipped(
        row("IDO", "NIFTY", "2026-12-15"),
        row("IDO", "NIFTY", "2027-03-30"),  # beyond 45 days
        row("IDF", "NIFTY", "2026-12-29", "", ""),  # a future
        row("IDO", "BANKNIFTY", "2026-12-15"),
    )
    found = source(lambda request: httpx.Response(200, content=content)).option_day(DAY)
    assert (found.day, found.holiday, found.fetched_at) == (DAY, False, NOW)
    [bar] = found.bars
    assert (bar.expiry, bar.strike, bar.lot_size) == (date(2026, 12, 15), Decimal(25000), 65)
    assert (bar.open_interest, bar.change_in_oi) == (650000, 13000)


def test_a_missing_file_is_a_holiday():
    found = source(lambda request: httpx.Response(404)).option_day(DAY)
    assert found.holiday
    assert found.bars == ()


def test_network_failures_and_bad_files_are_option_data_errors():
    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("down", request=request)

    with pytest.raises(OptionDataError, match="2026-12-07"):
        source(down).option_day(DAY)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("fo.csv", "A,B\n1,2\n")
    bad = buffer.getvalue()
    with pytest.raises(OptionDataError, match="unknown bhavcopy header"):
        source(lambda request: httpx.Response(200, content=bad)).option_day(DAY)


def test_the_real_client_looks_like_a_browser():
    client = new_nse_client()
    assert client.headers["User-Agent"] == "Mozilla/5.0"
    client.close()
