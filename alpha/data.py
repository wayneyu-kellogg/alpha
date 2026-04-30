from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import yfinance as yf

from alpha.config import PRICES_DIR


def _parquet_path(ticker: str) -> Path:
    return PRICES_DIR / f"{ticker.upper()}.parquet"


def fetch_and_store(ticker: str, start_date: str | None = None) -> pd.DataFrame:
    """Download OHLCV from yfinance and append new rows to per-ticker Parquet.

    On first call (no Parquet yet), fetches 5 years of history.
    On subsequent calls, fetches only since the last stored date.
    Returns the full stored DataFrame.
    """
    PRICES_DIR.mkdir(parents=True, exist_ok=True)
    path = _parquet_path(ticker)

    existing: pd.DataFrame | None = None
    if path.exists():
        existing = pd.read_parquet(path)
        existing.index = pd.to_datetime(existing.index)
        if start_date is None:
            last = existing.index.max().date()
            next_day = last + timedelta(days=1)
            if next_day > date.today():
                return existing  # already current, nothing to fetch
            start_date = str(next_day)

    if start_date is None:
        start_date = str(date.today() - timedelta(days=5 * 365))

    end_date = str(date.today() + timedelta(days=1))  # inclusive of today
    raw = yf.download(ticker, start=start_date, end=end_date, auto_adjust=True, progress=False)

    if raw.empty:
        if existing is not None:
            return existing
        return pd.DataFrame()

    # yfinance multi-level columns when downloading single ticker — flatten
    if isinstance(raw.columns, pd.MultiIndex):
        raw.columns = raw.columns.get_level_values(0)

    raw.index = pd.to_datetime(raw.index)
    raw.index.name = "Date"

    if existing is not None:
        combined = pd.concat([existing, raw])
        combined = combined[~combined.index.duplicated(keep="last")]
        combined.sort_index(inplace=True)
    else:
        combined = raw

    combined.to_parquet(path)
    return combined


def load_prices(ticker: str, n_rows: int | None = None) -> pd.DataFrame:
    """Load stored price history for a ticker.

    Returns a Date-indexed DataFrame with OHLCV columns.
    Optionally returns only the last n_rows rows.
    """
    path = _parquet_path(ticker)
    if not path.exists():
        raise FileNotFoundError(f"No price data for {ticker}. Run fetch_and_store first.")

    df = pd.read_parquet(path)
    df.index = pd.to_datetime(df.index)
    df.sort_index(inplace=True)

    if n_rows is not None:
        df = df.iloc[-n_rows:]

    return df
