"""Plotting helpers for notebooks and Streamlit."""

from __future__ import annotations

from typing import Iterable, Optional

import pandas as pd


def plot_candles_mpl(df: pd.DataFrame, mav: Optional[Iterable[int]] = None):
    """Plot candlestick chart with mplfinance if available."""
    try:
        import mplfinance as mpf
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("mplfinance 尚未安裝") from exc

    mpf.plot(
        df,
        type="candle",
        volume=True,
        mav=mav,
        style="yahoo",
    )


def plot_candles_plotly(df: pd.DataFrame):
    """Return a plotly candlestick figure."""
    import plotly.graph_objects as go

    fig = go.Figure(
        data=[
            go.Candlestick(
                x=df.index,
                open=df["Open"],
                high=df["High"],
                low=df["Low"],
                close=df["Close"],
                name="Price",
            )
        ]
    )
    fig.update_layout(xaxis_rangeslider_visible=False)
    return fig
