import sqlite3
import tempfile
from pathlib import Path

import pytest

import alpha.config as config


@pytest.fixture(autouse=True)
def temp_db(tmp_path):
    original = config.DB_PATH
    config.DB_PATH = tmp_path / "test_predictions.db"
    yield
    config.DB_PATH = original


def test_init_db_creates_table():
    from alpha.predictions import init_db

    init_db()
    assert config.DB_PATH.exists()
    conn = sqlite3.connect(config.DB_PATH)
    tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    conn.close()
    assert ("predictions",) in tables


def test_save_and_load_prediction():
    from alpha.predictions import init_db, load_predictions, save_prediction

    init_db()
    save_prediction(
        ticker="AAPL",
        predicted_close=190.0,
        context_last_close=185.0,
        run_date="2026-04-30",
        context_end_date="2026-04-30",
        predicted_for_date="2026-05-01",
    )
    df = load_predictions("AAPL")
    assert len(df) == 1
    assert df["predicted_close"].iloc[0] == pytest.approx(190.0)


def test_duplicate_prediction_ignored():
    from alpha.predictions import init_db, load_predictions, save_prediction

    init_db()
    for _ in range(3):
        save_prediction(
            ticker="AAPL",
            predicted_close=190.0,
            context_last_close=185.0,
            run_date="2026-04-30",
            context_end_date="2026-04-30",
            predicted_for_date="2026-05-01",
        )
    assert len(load_predictions("AAPL")) == 1


def test_record_actual_fills_fields():
    from alpha.predictions import init_db, load_predictions, record_actual, save_prediction

    init_db()
    save_prediction(
        ticker="AAPL",
        predicted_close=190.0,
        context_last_close=185.0,
        run_date="2026-04-29",
        context_end_date="2026-04-29",
        predicted_for_date="2026-04-30",
    )
    record_actual("AAPL", "2026-04-30", actual_close=192.0)

    df = load_predictions("AAPL")
    row = df.iloc[0]
    assert row["actual_close"] == pytest.approx(192.0)
    assert row["pct_error"] == pytest.approx((192.0 - 190.0) / 192.0 * 100)
    assert row["direction_correct"] == 1  # both actual and predicted went up from 185


def test_direction_correct_down():
    from alpha.predictions import init_db, load_predictions, record_actual, save_prediction

    init_db()
    save_prediction(
        ticker="MSFT",
        predicted_close=400.0,
        context_last_close=410.0,
        run_date="2026-04-29",
        context_end_date="2026-04-29",
        predicted_for_date="2026-04-30",
    )
    record_actual("MSFT", "2026-04-30", actual_close=405.0)

    df = load_predictions("MSFT")
    # actual went down from 410→405, predicted went down 410→400: both down → correct
    assert df.iloc[0]["direction_correct"] == 1


def test_get_pending_actuals():
    from alpha.predictions import get_pending_actuals, init_db, record_actual, save_prediction

    init_db()
    save_prediction(
        ticker="NVDA",
        predicted_close=900.0,
        context_last_close=880.0,
        run_date="2026-04-01",
        context_end_date="2026-04-01",
        predicted_for_date="2026-04-02",
    )
    pending = get_pending_actuals()
    assert len(pending) == 1

    record_actual("NVDA", "2026-04-02", actual_close=905.0)
    pending_after = get_pending_actuals()
    assert len(pending_after) == 0
