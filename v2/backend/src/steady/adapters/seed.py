"""The stock list Drawdown Reversion scans, shipped with the code."""

import json
from importlib import resources

from steady import seeds
from steady.constants import UNIVERSE_FILE
from steady.domain import Listing


def load_universe() -> list[Listing]:
    """Nifty 500 members when the file was made."""
    rows = json.loads(resources.files(seeds).joinpath(UNIVERSE_FILE).read_text())
    return [Listing(**row) for row in rows]
