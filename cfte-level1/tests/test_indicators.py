import math

from cfte.data import load_sample_data
from cfte.indicators import add_indicators


def test_indicator_columns_and_nan_ratio():
    df = load_sample_data()
    out = add_indicators(df)
    expected_cols = ["MA20", "MA50", "RSI14", "MACD", "MACD_SIGNAL", "ATR14", "ADX14"]
    for col in expected_cols:
        assert col in out.columns
    assert len(out) == len(df)
    nan_ratio = out[expected_cols].isna().mean().mean()
    assert nan_ratio <= 0.3
    assert math.isfinite(out["MA20"].dropna().iloc[-1])
