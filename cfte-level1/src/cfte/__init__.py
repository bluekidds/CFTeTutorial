"""CFTe Level I tutorial package."""

from .config import DEFAULT_TICKER, DEFAULT_START_DATE
from .data import DataDownloadError, download_data, get_price_data, load_sample_data
from .indicators import add_indicators
from .backtest import BacktestResult, backtest_ma_crossover

__all__ = [
    "DEFAULT_TICKER",
    "DEFAULT_START_DATE",
    "DataDownloadError",
    "download_data",
    "get_price_data",
    "load_sample_data",
    "add_indicators",
    "BacktestResult",
    "backtest_ma_crossover",
]
