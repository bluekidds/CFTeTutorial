# CFTe Level I 技術分析教學專案

本專案提供 CFTe Level I 技術分析學習素材與範例程式，包含 8 份 Notebook、測驗、以及可互動的 Streamlit 應用。

## 安裝

```bash
cd cfte-level1
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 快速開始

### 執行 Streamlit App

```bash
streamlit run app/streamlit_app.py
```

### 執行測試

```bash
pytest -q
```

### 執行 Notebooks

建議使用 VS Code 或 Jupyter Lab 開啟 `notebooks/` 內的 `.ipynb`。

## 專案結構 (8 週對應)

- `notebooks/01_charts_scaling.ipynb`：第 1 週 Charts & Scaling
- `notebooks/02_dow_trendlines.ipynb`：第 2 週 Dow & Trendlines
- `notebooks/03_support_resistance_patterns.ipynb`：第 3 週 Support/Resistance & Patterns
- `notebooks/04_candlesticks.ipynb`：第 4 週 Candlesticks
- `notebooks/05_point_and_figure.ipynb`：第 5 週 Point & Figure
- `notebooks/06_ma_oscillators.ipynb`：第 6 週 MA & Oscillators
- `notebooks/07_breadth_relative_strength.ipynb`：第 7 週 Breadth & Relative Strength
- `notebooks/08_system_risk_backtest.ipynb`：第 8 週 System & Risk

## 常見問題排除

- **yfinance 下載失敗**：
  - 確認網路連線與 ticker 正確。
  - Notebook 與 App 會自動切換到合成樣本資料以避免中斷。

- **pandas_ta 無法安裝**：
  - 專案內已提供純 pandas fallback，仍可正常計算 MA/RSI/MACD/ATR/ADX。

## 資料下載

使用 `scripts/download_sample_data.py` 下載並保存樣本資料：

```bash
python scripts/download_sample_data.py
```
