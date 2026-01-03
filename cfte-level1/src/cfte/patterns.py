"""Pattern utilities (swing highs/lows, support/resistance)."""

from __future__ import annotations

import pandas as pd


def swing_high_low(df: pd.DataFrame, window: int = 3) -> pd.DataFrame:
    """Identify swing highs and lows based on a rolling window."""
    df = df.copy()
    highs = df["High"]
    lows = df["Low"]
    df["SwingHigh"] = highs == highs.rolling(window * 2 + 1, center=True).max()
    df["SwingLow"] = lows == lows.rolling(window * 2 + 1, center=True).min()
    return df


def support_resistance_levels(df: pd.DataFrame, window: int = 20) -> pd.DataFrame:
    """Compute simple support/resistance zones via rolling extrema."""
    df = df.copy()
    df["Support"] = df["Low"].rolling(window).min()
    df["Resistance"] = df["High"].rolling(window).max()
    return df
