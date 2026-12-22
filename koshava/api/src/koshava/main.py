"""The production app: `uvicorn koshava.main:app`."""

from koshava.app import create_app
from koshava.config import Settings

app = create_app(Settings())
