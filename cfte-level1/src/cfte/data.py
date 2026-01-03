"""Data utilities for fetching and loading price data."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Optional, Tuple

try:
    import numpy as np
except Exception:  # pragma: no cover - fallback for minimal environments
    np = None
import pandas as pd

from .config import DEFAULT_DATA_DIR, DEFAULT_START_DATE

try:
    import yfinance as yf
except Exception:  # pragma: no cover - handled gracefully
    yf = None


class DataDownloadError(RuntimeError):
    """Raised when price data cannot be downloaded."""


@dataclass
class DataResult:
    data: pd.DataFrame
    message: str


def _normalize_prices(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if df.empty:
        return df
    df.columns = [c.title().replace(" ", "") for c in df.columns]
    expected = {"Open", "High", "Low", "Close", "AdjClose", "Volume"}
    missing = expected.difference(df.columns)
    for col in missing:
        df[col] = np.nan
    df = df.sort_index()
    return df


def download_data(
    ticker: str,
    start: str = DEFAULT_START_DATE,
    end: Optional[str] = None,
    auto_adjust: bool = True,
    raise_on_error: bool = False,
) -> DataResult:
    """Download data from Yahoo Finance with graceful failure."""
    if end is None:
        end = date.today().isoformat()
    if yf is None:
        message = "yfinance 無法使用，請確認依賴已安裝。"
        if raise_on_error:
            raise DataDownloadError(message)
        return DataResult(pd.DataFrame(), message)

    try:
        df = yf.download(
            ticker,
            start=start,
            end=end,
            auto_adjust=auto_adjust,
            progress=False,
        )
    except Exception as exc:
        message = f"yfinance 下載失敗：{exc}"
        if raise_on_error:
            raise DataDownloadError(message) from exc
        return DataResult(pd.DataFrame(), message)

    if df is None or df.empty:
        message = "查無資料或下載失敗，請確認 ticker 與網路狀態。"
        if raise_on_error:
            raise DataDownloadError(message)
        return DataResult(pd.DataFrame(), message)

    return DataResult(_normalize_prices(df), "ok")


def load_sample_data(path: Optional[str] = None) -> pd.DataFrame:
    """Load locally cached sample data, or generate synthetic data."""
    if path is None:
        path = DEFAULT_DATA_DIR
    csv_path = Path(path) / "sample_prices.csv"
    if csv_path.exists():
        df = pd.read_csv(csv_path, parse_dates=["Date"], index_col="Date")
        return _normalize_prices(df)

    dates = pd.date_range(start="2020-01-01", periods=200, freq="B")
    if np is None:
        import random

        random.seed(42)
        price = []
        current = 300.0
        for _ in range(len(dates)):
            current += random.uniform(-1, 1)
            price.append(current)
        high = [p + random.uniform(0.5, 1.5) for p in price]
        low = [p - random.uniform(0.5, 1.5) for p in price]
        open_ = [p + random.uniform(-0.5, 0.5) for p in price]
        close = [p + random.uniform(-0.5, 0.5) for p in price]
        volume = [random.randint(1_000_000, 3_000_000) for _ in price]
    else:
        rng = np.random.default_rng(42)
        price = 300 + rng.normal(0, 1, size=len(dates)).cumsum()
        high = price + rng.uniform(0.5, 1.5, size=len(dates))
        low = price - rng.uniform(0.5, 1.5, size=len(dates))
        open_ = price + rng.normal(0, 0.5, size=len(dates))
        close = price + rng.normal(0, 0.5, size=len(dates))
        volume = rng.integers(1_000_000, 3_000_000, size=len(dates))
    df = pd.DataFrame(
        {
            "Open": open_,
            "High": high,
            "Low": low,
            "Close": close,
            "AdjClose": close,
            "Volume": volume,
        },
        index=dates,
    )
    return _normalize_prices(df)


def get_price_data(
    ticker: str,
    start: str = DEFAULT_START_DATE,
    end: Optional[str] = None,
    auto_adjust: bool = True,
    fallback_to_sample: bool = True,
) -> DataResult:
    """Fetch data from Yahoo Finance, optionally fallback to sample data."""
    result = download_data(
        ticker=ticker,
        start=start,
        end=end,
        auto_adjust=auto_adjust,
        raise_on_error=False,
    )
    if result.data.empty and fallback_to_sample:
        sample = load_sample_data()
        message = (
            result.message
            + "（已改用本地或合成樣本資料，僅供教學展示）"
        )
        return DataResult(sample, message)
    return result
