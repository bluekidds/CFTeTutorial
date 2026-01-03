"""Project-wide configuration."""

from __future__ import annotations

from datetime import date

DEFAULT_TICKER = "SPY"
DEFAULT_START_DATE = "2020-01-01"
DEFAULT_END_DATE = date.today().isoformat()
DEFAULT_DATA_DIR = "data/processed"
