"""
alpha/sync.py — Push local data to Supabase after each daily run.

Requires: pip install supabase python-dotenv

Environment variables (in .env at project root):
    SUPABASE_URL         — https://xxxx.supabase.co
    SUPABASE_SERVICE_KEY — service_role key (write access)

If either env var is absent, all functions no-op silently so local-only
runs are never affected.
"""
from __future__ import annotations

import os
from datetime import date, timedelta
from typing import Any

import pandas as pd

_client = None
_client_checked = False


def _get_client():
    global _client, _client_checked
    if _client_checked:
        return _client
    _client_checked = True

    url = os.environ.get("SUPABASE_URL", "").strip()
    key = os.environ.get("SUPABASE_SERVICE_KEY", "").strip()
    if not url or not key:
        return None

    try:
        from supabase import create_client
        _client = create_client(url, key)
    except Exception as exc:
        print(f"[sync] WARNING: could not init Supabase client: {exc}")
    return _client


def push_prices(ticker: str, days: int = 365) -> None:
    """Upsert the last `days` rows of price history into Supabase."""
    client = _get_client()
    if client is None:
        return

    try:
        from alpha.data import load_prices
        df = load_prices(ticker)
    except FileNotFoundError:
        print(f"[sync] {ticker}: no local price data, skipping")
        return

    cutoff = pd.Timestamp(date.today() - timedelta(days=days))
    df = df[df.index >= cutoff].copy()
    if df.empty:
        return

    rows: list[dict[str, Any]] = [
        {
            "ticker": ticker.upper(),
            "date":   ts.strftime("%Y-%m-%d"),
            "close":  round(float(row["Close"]), 4),
            "high":   round(float(row["High"]),  4),
            "low":    round(float(row["Low"]),   4),
            "open":   round(float(row["Open"]),  4),
            "volume": int(row["Volume"]),
        }
        for ts, row in df.iterrows()
    ]

    _upsert_batched(client, "prices", rows, conflict_columns="ticker,date", update_on_conflict=False)
    print(f"[sync] {ticker}: pushed {len(rows)} price rows")


def push_predictions(ticker: str) -> None:
    """Upsert all predictions for a ticker into Supabase."""
    client = _get_client()
    if client is None:
        return

    try:
        from alpha.predictions import load_predictions
        df = load_predictions(ticker)
    except Exception as exc:
        print(f"[sync] {ticker}: error loading predictions — {exc}")
        return

    if df.empty:
        return

    rows: list[dict[str, Any]] = []
    for _, row in df.iterrows():
        r: dict[str, Any] = {
            "ticker":             row["ticker"],
            "run_date":           row["run_date"],
            "context_end_date":   row["context_end_date"],
            "predicted_for_date": row["predicted_for_date"],
            "predicted_close":    round(float(row["predicted_close"]), 4),
            "context_last_close": round(float(row["context_last_close"]), 4),
        }
        # Only include resolved fields when non-null to avoid overwriting
        # previously synced actuals during a re-run that hasn't filled them yet.
        if pd.notna(row.get("actual_close")):
            r["actual_close"] = round(float(row["actual_close"]), 4)
        if pd.notna(row.get("pct_error")):
            r["pct_error"] = round(float(row["pct_error"]), 6)
        if pd.notna(row.get("direction_correct")):
            r["direction_correct"] = int(row["direction_correct"])
        rows.append(r)

    _upsert_batched(client, "predictions", rows, conflict_columns="ticker,predicted_for_date", update_on_conflict=True)
    print(f"[sync] {ticker}: pushed {len(rows)} prediction rows")


def sync_all(tickers: list[str]) -> None:
    if _get_client() is None:
        return
    for ticker in tickers:
        push_prices(ticker)
        push_predictions(ticker)


def _upsert_batched(
    client,
    table: str,
    rows: list[dict[str, Any]],
    conflict_columns: str,
    update_on_conflict: bool = True,
    batch_size: int = 500,
) -> None:
    for i in range(0, len(rows), batch_size):
        batch = rows[i: i + batch_size]
        try:
            client.table(table).upsert(
                batch,
                on_conflict=conflict_columns,
                ignore_duplicates=not update_on_conflict,
            ).execute()
        except Exception as exc:
            print(f"[sync] ERROR upserting batch into {table}: {exc}")
            raise
