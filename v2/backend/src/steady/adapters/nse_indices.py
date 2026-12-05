"""Index member lists from the NSE archive: one CSV per index, published by NSE Indices."""

import csv
import io

import httpx2 as httpx

from steady.constants import FNO_KEY, FNO_LOT_COLUMN, FNO_STOCKS_MARKER, NSE_FNO_URL, NSE_INDEX_URL
from steady.domain import IndexMember
from steady.ports import IndexSourceError

COLUMNS = ("Symbol", "Company Name", "Industry", "ISIN Code")


def parse_members(text: str) -> list[IndexMember]:
    """Turns the CSV into members, skipping blank rows. Raises IndexSourceError."""
    rows = list(csv.DictReader(io.StringIO(text)))
    if not rows or any(c not in rows[0] for c in COLUMNS):
        raise IndexSourceError("Unexpected index file")
    return [
        IndexMember(
            r["Symbol"].strip(),
            r["Company Name"].strip(),
            r["Industry"].strip(),
            r["ISIN Code"].strip(),
        )
        for r in rows
        if (r["Symbol"] or "").strip()
    ]


def parse_fno(text: str) -> list[IndexMember]:
    """Single stocks from NSE's F&O lot-size file, with this month's lot. Raises IndexSourceError.

    The file lists index underlyings first, then a marker row, then one row per stock.
    """
    rows = [[c.strip() for c in r] for r in csv.reader(io.StringIO(text))]
    starts = [i for i, r in enumerate(rows) if r and r[0] == FNO_STOCKS_MARKER]
    if not starts:
        raise IndexSourceError("Unexpected F&O file")
    members = [
        IndexMember(
            r[1], r[0], "", "", int(r[FNO_LOT_COLUMN]) if r[FNO_LOT_COLUMN].isdigit() else None
        )
        for r in rows[starts[0] + 1 :]
        if len(r) > FNO_LOT_COLUMN and r[1]
    ]
    if not members:
        raise IndexSourceError("Empty F&O file")
    return members


class NseIndices:
    def __init__(self, client: httpx.Client) -> None:
        self._client = client

    def members(self, key: str) -> list[IndexMember]:
        try:
            url = NSE_FNO_URL if key == FNO_KEY else NSE_INDEX_URL.format(key)
            response = self._client.get(url)
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise IndexSourceError(f"Could not fetch the {key} list") from error
        return parse_fno(response.text) if key == FNO_KEY else parse_members(response.text)
