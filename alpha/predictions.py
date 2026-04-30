import sqlite3
from datetime import date, timedelta

import pandas as pd

from alpha.config import DB_PATH


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker              TEXT    NOT NULL,
                run_date            TEXT    NOT NULL,
                context_end_date    TEXT    NOT NULL,
                predicted_for_date  TEXT    NOT NULL,
                predicted_close     REAL    NOT NULL,
                context_last_close  REAL    NOT NULL,
                actual_close        REAL,
                pct_error           REAL,
                direction_correct   INTEGER,
                UNIQUE (ticker, predicted_for_date)
            )
        """)


def save_prediction(
    ticker: str,
    predicted_close: float,
    context_last_close: float,
    context_end_date: str | None = None,
    run_date: str | None = None,
    predicted_for_date: str | None = None,
) -> None:
    today = str(date.today())
    tomorrow = str(date.today() + timedelta(days=1))

    with _connect() as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO predictions
                (ticker, run_date, context_end_date, predicted_for_date,
                 predicted_close, context_last_close)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                ticker.upper(),
                run_date or today,
                context_end_date or today,
                predicted_for_date or tomorrow,
                predicted_close,
                context_last_close,
            ),
        )


def record_actual(ticker: str, actual_date: str, actual_close: float) -> None:
    """Fill in actual_close, pct_error, and direction_correct for a resolved prediction."""
    with _connect() as conn:
        row = conn.execute(
            "SELECT id, predicted_close, context_last_close FROM predictions "
            "WHERE ticker = ? AND predicted_for_date = ? AND actual_close IS NULL",
            (ticker.upper(), actual_date),
        ).fetchone()

        if row is None:
            return

        row_id, predicted, prev_close = row
        pct_error = (actual_close - predicted) / actual_close * 100
        direction_correct = int(
            (actual_close - prev_close) * (predicted - prev_close) > 0
        )

        conn.execute(
            "UPDATE predictions SET actual_close=?, pct_error=?, direction_correct=? WHERE id=?",
            (actual_close, pct_error, direction_correct, row_id),
        )


def get_pending_actuals() -> pd.DataFrame:
    """Return predictions whose target date has passed but actual_close is still NULL."""
    today = str(date.today())
    with _connect() as conn:
        return pd.read_sql_query(
            "SELECT * FROM predictions WHERE predicted_for_date <= ? AND actual_close IS NULL",
            conn,
            params=(today,),
        )


def load_predictions(ticker: str | None = None) -> pd.DataFrame:
    with _connect() as conn:
        if ticker:
            return pd.read_sql_query(
                "SELECT * FROM predictions WHERE ticker = ? ORDER BY predicted_for_date",
                conn,
                params=(ticker.upper(),),
            )
        return pd.read_sql_query(
            "SELECT * FROM predictions ORDER BY ticker, predicted_for_date", conn
        )
