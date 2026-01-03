"""Download sample data and save to data/processed."""

from __future__ import annotations

from pathlib import Path

from cfte.config import DEFAULT_DATA_DIR, DEFAULT_START_DATE, DEFAULT_TICKER
from cfte.data import download_data


def main() -> None:
    result = download_data(DEFAULT_TICKER, start=DEFAULT_START_DATE)
    output_dir = Path(DEFAULT_DATA_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)
    if result.data.empty:
        raise SystemExit(result.message)
    path = output_dir / "sample_prices.csv"
    result.data.to_csv(path, index_label="Date")
    print(f"Saved sample data to {path}")


if __name__ == "__main__":
    main()
