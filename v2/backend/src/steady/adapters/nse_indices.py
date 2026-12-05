"""Index member lists from the NSE archive: one CSV per index, published by NSE Indices."""

import csv
import io

import httpx2 as httpx

from steady.constants import NSE_INDEX_URL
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


class NseIndices:
    def __init__(self, client: httpx.Client) -> None:
        self._client = client

    def members(self, key: str) -> list[IndexMember]:
        try:
            response = self._client.get(NSE_INDEX_URL.format(key))
            response.raise_for_status()
        except httpx.HTTPError as error:
            raise IndexSourceError(f"Could not fetch the {key} list") from error
        return parse_members(response.text)
