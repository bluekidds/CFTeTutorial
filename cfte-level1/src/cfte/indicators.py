"""Indicator calculation utilities."""

from __future__ import annotations

import pandas as pd

try:
    import pandas_ta as ta
except Exception:  # pragma: no cover
    ta = None


def _ema(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False).mean()


def _rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs = avg_gain / avg_loss.replace(0, pd.NA)
    return 100 - (100 / (1 + rs))


def _atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
    high_low = df["High"] - df["Low"]
    high_close = (df["High"] - df["Close"].shift()).abs()
    low_close = (df["Low"] - df["Close"].shift()).abs()
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    return tr.rolling(period).mean()


def _adx(df: pd.DataFrame, period: int = 14) -> pd.Series:
    high = df["High"]
    low = df["Low"]
    close = df["Close"]
    plus_dm = high.diff()
    minus_dm = low.diff().abs()
    plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0.0)
    minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0.0)
    tr = pd.concat(
        [(high - low), (high - close.shift()).abs(), (low - close.shift()).abs()],
        axis=1,
    ).max(axis=1)
    atr = tr.rolling(period).mean()
    plus_di = 100 * (plus_dm.rolling(period).sum() / atr)
    minus_di = 100 * (minus_dm.rolling(period).sum() / atr)
    dx = (abs(plus_di - minus_di) / (plus_di + minus_di)) * 100
    return dx.rolling(period).mean()


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add common indicators (MA, RSI, MACD, ATR, ADX)."""
    df = df.copy()
    close = df["Close"]

    if ta is not None:
        df["MA20"] = ta.sma(close, length=20)
        df["MA50"] = ta.sma(close, length=50)
        df["RSI14"] = ta.rsi(close, length=14)
        macd = ta.macd(close)
        if macd is not None:
            df["MACD"] = macd["MACD_12_26_9"]
            df["MACD_SIGNAL"] = macd["MACDs_12_26_9"]
        df["ATR14"] = ta.atr(df["High"], df["Low"], close, length=14)
        df["ADX14"] = ta.adx(df["High"], df["Low"], close, length=14)["ADX_14"]
    else:
        df["MA20"] = close.rolling(20).mean()
        df["MA50"] = close.rolling(50).mean()
        df["RSI14"] = _rsi(close, 14)
        ema12 = _ema(close, 12)
        ema26 = _ema(close, 26)
        df["MACD"] = ema12 - ema26
        df["MACD_SIGNAL"] = _ema(df["MACD"], 9)
        df["ATR14"] = _atr(df, 14)
        df["ADX14"] = _adx(df, 14)

    return df
