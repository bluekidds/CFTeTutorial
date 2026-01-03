"""Minimal backtesting utilities."""

from __future__ import annotations

from dataclasses import dataclass

from math import inf
import pandas as pd


@dataclass
class BacktestResult:
    trades: pd.DataFrame
    equity_curve: pd.DataFrame
    metrics: dict


def backtest_ma_crossover(
    df: pd.DataFrame,
    fast: int = 20,
    slow: int = 50,
    risk_pct: float = 0.01,
    initial_capital: float = 100_000.0,
) -> BacktestResult:
    """Simple moving-average crossover with fixed risk percentage sizing."""
    data = df.copy().dropna(subset=["Close"])
    data["FastMA"] = data["Close"].rolling(fast).mean()
    data["SlowMA"] = data["Close"].rolling(slow).mean()
    data["Signal"] = 0
    data.loc[data["FastMA"] > data["SlowMA"], "Signal"] = 1
    data["Position"] = data["Signal"].shift(1).fillna(0)
    data["Return"] = data["Close"].pct_change().fillna(0)

    equity = [initial_capital]
    positions = []
    trades = []
    capital = initial_capital

    for idx, row in data.iterrows():
        position = row["Position"]
        price = row["Close"]

        if positions and position == 0:
            entry = positions.pop()
            pnl = (price - entry["entry_price"]) * entry["shares"]
            capital += pnl
            trades.append(
                {
                    "EntryDate": entry["entry_date"],
                    "ExitDate": idx,
                    "EntryPrice": entry["entry_price"],
                    "ExitPrice": price,
                    "Shares": entry["shares"],
                    "PnL": pnl,
                }
            )

        if not positions and position == 1:
            risk_amount = capital * risk_pct
            shares = max(int(risk_amount / price), 1)
            positions.append({"entry_date": idx, "entry_price": price, "shares": shares})

        if positions:
            pnl = (price - positions[0]["entry_price"]) * positions[0]["shares"]
            equity.append(capital + pnl)
        else:
            equity.append(capital)

    equity_curve = pd.DataFrame(
        {"Equity": equity[1:]}, index=data.index
    )
    trades_df = pd.DataFrame(trades)
    metrics = _calc_metrics(trades_df, equity_curve)
    return BacktestResult(trades_df, equity_curve, metrics)


def _calc_metrics(trades: pd.DataFrame, equity: pd.DataFrame) -> dict:
    if trades.empty:
        return {
            "win_rate": 0.0,
            "profit_factor": 0.0,
            "max_drawdown": 0.0,
            "expectancy": 0.0,
        }
    wins = trades[trades["PnL"] > 0]
    losses = trades[trades["PnL"] <= 0]
    win_rate = len(wins) / len(trades) if len(trades) else 0.0
    profit_factor = wins["PnL"].sum() / abs(losses["PnL"].sum()) if not losses.empty else inf

    peak = equity["Equity"].cummax()
    drawdown = (equity["Equity"] - peak) / peak
    max_drawdown = drawdown.min() if not drawdown.empty else 0.0

    expectancy = trades["PnL"].mean() if len(trades) else 0.0

    return {
        "win_rate": float(win_rate),
        "profit_factor": float(profit_factor) if profit_factor != inf else float("inf"),
        "max_drawdown": float(max_drawdown),
        "expectancy": float(expectancy),
    }
