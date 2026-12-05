"""Index member lists from the NSE archive."""

import httpx2 as httpx
import pytest

from steady.adapters.nse_indices import NseIndices, parse_members
from steady.domain import IndexMember
from steady.ports import IndexSourceError

CSV = (
    "Company Name,Industry,Symbol,Series,ISIN Code\n"
    "Infosys Ltd.,Information Technology,INFY,EQ,INE009A01021\n"
    " Tata Consultancy Services Ltd. , Information Technology , TCS ,EQ, INE467B01029 \n"
    ",,,,\n"
)


def test_reads_members_and_trims_spaces_and_blank_rows():
    assert parse_members(CSV) == [
        IndexMember("INFY", "Infosys Ltd.", "Information Technology", "INE009A01021"),
        IndexMember(
            "TCS", "Tata Consultancy Services Ltd.", "Information Technology", "INE467B01029"
        ),
    ]


@pytest.mark.parametrize("text", ["", "Name,Code\nA,B\n", "<html>blocked</html>"])
def test_an_unexpected_file_is_an_error(text: str):
    with pytest.raises(IndexSourceError):
        parse_members(text)


def test_fetches_the_file_for_the_key():
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return httpx.Response(200, text=CSV)

    source = NseIndices(httpx.Client(transport=httpx.MockTransport(handler)))
    assert [m.symbol for m in source.members("niftyit")] == ["INFY", "TCS"]
    assert seen == ["https://nsearchives.nseindia.com/content/indices/ind_niftyitlist.csv"]


@pytest.mark.parametrize(
    "fail",
    [
        lambda r: httpx.Response(403, text="denied"),
        lambda r: (_ for _ in ()).throw(httpx.ConnectError("down")),
    ],
)
def test_a_refused_or_failed_fetch_is_an_error(fail):
    source = NseIndices(httpx.Client(transport=httpx.MockTransport(fail)))
    with pytest.raises(IndexSourceError, match="niftybank"):
        source.members("niftybank")
