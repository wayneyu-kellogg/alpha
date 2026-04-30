import tempfile
from pathlib import Path
from unittest import mock

import pandas as pd
import pytest

yfinance = pytest.importorskip("yfinance", reason="yfinance not installed — run inside conda env `alpha`")

import alpha.config as config


@pytest.fixture(autouse=True)
def temp_prices_dir(tmp_path):
    original = config.PRICES_DIR
    config.PRICES_DIR = tmp_path / "prices"
    yield
    config.PRICES_DIR = original


def _make_ohlcv(n: int = 100) -> pd.DataFrame:
    idx = pd.date_range("2024-01-01", periods=n, freq="B")
    import numpy as np
    close = 150.0 + np.cumsum(np.random.randn(n) * 0.5)
    return pd.DataFrame(
        {"Open": close, "High": close * 1.01, "Low": close * 0.99, "Close": close, "Volume": 1_000_000},
        index=idx,
    )


def test_fetch_and_store_creates_parquet():
    from alpha.data import fetch_and_store, load_prices

    sample = _make_ohlcv(60)
    with mock.patch("yfinance.download", return_value=sample):
        df = fetch_and_store("AAPL")

    assert len(df) == 60
    assert "Close" in df.columns
    parquet = config.PRICES_DIR / "AAPL.parquet"
    assert parquet.exists()


def test_fetch_and_store_incremental_append():
    from alpha.data import fetch_and_store

    first = _make_ohlcv(60)
    second = _make_ohlcv(10)
    second.index = pd.date_range(first.index[-1] + pd.Timedelta(days=1), periods=10, freq="B")

    with mock.patch("yfinance.download", return_value=first):
        fetch_and_store("MSFT")
    with mock.patch("yfinance.download", return_value=second):
        df = fetch_and_store("MSFT")

    assert len(df) == 70


def test_load_prices_raises_if_missing():
    from alpha.data import load_prices

    with pytest.raises(FileNotFoundError):
        load_prices("NONEXISTENT")


def test_load_prices_n_rows():
    from alpha.data import fetch_and_store, load_prices

    sample = _make_ohlcv(100)
    with mock.patch("yfinance.download", return_value=sample):
        fetch_and_store("GOOG")

    tail = load_prices("GOOG", n_rows=20)
    assert len(tail) == 20
