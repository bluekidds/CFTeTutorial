"""Streamlit app for CFTe Level I demo."""

from __future__ import annotations

from datetime import date

import pandas as pd
import streamlit as st

from cfte.backtest import backtest_ma_crossover
from cfte.config import DEFAULT_START_DATE, DEFAULT_TICKER
from cfte.data import get_price_data
from cfte.indicators import add_indicators

try:
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
except ImportError as exc:  # pragma: no cover
    raise RuntimeError("plotly 尚未安裝") from exc


st.set_page_config(page_title="CFTe Level I 技術分析", layout="wide")

st.title("CFTe Level I 技術分析教學")

with st.sidebar:
    st.header("設定")
    ticker = st.text_input("Ticker", value=DEFAULT_TICKER)
    start = st.date_input("開始日期", value=pd.to_datetime(DEFAULT_START_DATE))
    end = st.date_input("結束日期", value=date.today())
    indicators = st.multiselect(
        "指標",
        ["MA20", "MA50", "RSI14", "MACD", "ATR14", "ADX14"],
        default=["MA20", "MA50"],
    )

result = get_price_data(ticker=ticker, start=start.isoformat(), end=end.isoformat())
if result.data.empty:
    st.error(result.message)
    st.stop()

st.caption(result.message)

price_data = add_indicators(result.data)

indicator_rows = 1
if any(ind in indicators for ind in ["RSI14", "MACD", "ATR14", "ADX14"]):
    indicator_rows = 2

fig = make_subplots(
    rows=indicator_rows,
    cols=1,
    shared_xaxes=True,
    vertical_spacing=0.1,
    row_heights=[0.7, 0.3] if indicator_rows == 2 else [1.0],
)

fig.add_trace(
    go.Candlestick(
        x=price_data.index,
        open=price_data["Open"],
        high=price_data["High"],
        low=price_data["Low"],
        close=price_data["Close"],
        name="Price",
    ),
    row=1,
    col=1,
)

if "MA20" in indicators:
    fig.add_trace(
        go.Scatter(x=price_data.index, y=price_data["MA20"], name="MA20"),
        row=1,
        col=1,
    )
if "MA50" in indicators:
    fig.add_trace(
        go.Scatter(x=price_data.index, y=price_data["MA50"], name="MA50"),
        row=1,
        col=1,
    )

if indicator_rows == 2:
    if "RSI14" in indicators:
        fig.add_trace(
            go.Scatter(x=price_data.index, y=price_data["RSI14"], name="RSI14"),
            row=2,
            col=1,
        )
    if "MACD" in indicators:
        fig.add_trace(
            go.Scatter(x=price_data.index, y=price_data["MACD"], name="MACD"),
            row=2,
            col=1,
        )
        fig.add_trace(
            go.Scatter(
                x=price_data.index,
                y=price_data["MACD_SIGNAL"],
                name="MACD_SIGNAL",
            ),
            row=2,
            col=1,
        )
    if "ATR14" in indicators:
        fig.add_trace(
            go.Scatter(x=price_data.index, y=price_data["ATR14"], name="ATR14"),
            row=2,
            col=1,
        )
    if "ADX14" in indicators:
        fig.add_trace(
            go.Scatter(x=price_data.index, y=price_data["ADX14"], name="ADX14"),
            row=2,
            col=1,
        )

fig.update_layout(height=700, xaxis_rangeslider_visible=False)

st.plotly_chart(fig, use_container_width=True)

st.subheader("簡單 MA 交叉回測")
backtest = backtest_ma_crossover(price_data)
metrics = backtest.metrics

col1, col2, col3, col4 = st.columns(4)
col1.metric("勝率", f"{metrics['win_rate']:.1%}")
col2.metric("盈虧比", f"{metrics['profit_factor']:.2f}")
col3.metric("最大回撤", f"{metrics['max_drawdown']:.2%}")
col4.metric("Expectancy", f"{metrics['expectancy']:.2f}")

st.dataframe(backtest.trades.tail(10))
