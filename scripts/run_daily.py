#!/usr/bin/env python3
"""Daily stock prediction runner.

Usage:
    python scripts/run_daily.py                      # normal daily run
    python scripts/run_daily.py --tickers AAPL MSFT  # override tickers
    python scripts/run_daily.py --report-only        # print accuracy, no prediction
    python scripts/run_daily.py --bootstrap          # force full 5-year refetch

Automate after market close (4:30 PM ET weekdays):
    30 16 * * 1-5 cd /path/to/alpha && conda run -n alpha python scripts/run_daily.py >> logs/daily.log 2>&1
"""
import argparse
import sys
from datetime import date
from pathlib import Path

# Allow running as `python scripts/run_daily.py` from project root
sys.path.insert(0, str(Path(__file__).parent.parent))

from alpha import accuracy, config, data, predictions
from alpha.model import load_model, predict_next_close

try:
    from alpha import sync as _sync
    _SYNC_AVAILABLE = True
except ImportError:
    _SYNC_AVAILABLE = False


def sync_to_supabase(tickers: list[str]) -> None:
    if not _SYNC_AVAILABLE:
        return
    import os
    if not os.environ.get("SUPABASE_URL") or not os.environ.get("SUPABASE_SERVICE_KEY"):
        return
    print(f"[{date.today()}] Syncing to Supabase...")
    _sync.sync_all(tickers)


def fill_actuals(tickers: list[str]) -> None:
    pending = predictions.get_pending_actuals()
    if pending.empty:
        return

    print(f"[{date.today()}] Filling {len(pending)} pending actual(s)...")
    for _, row in pending.iterrows():
        ticker = row["ticker"]
        if ticker not in tickers:
            continue
        try:
            prices = data.load_prices(ticker)
            target = row["predicted_for_date"]
            if target in prices.index.strftime("%Y-%m-%d").tolist():
                actual = float(prices.loc[prices.index.strftime("%Y-%m-%d") == target, "Close"].iloc[0])
                predictions.record_actual(ticker, target, actual)
                print(f"  {ticker} {target}: actual={actual:.2f}")
            else:
                print(f"  {ticker} {target}: not yet in price data, skipping")
        except Exception as exc:
            print(f"  {ticker}: error filling actual — {exc}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Daily stock price prediction with TimesFM")
    parser.add_argument("--tickers", nargs="+", metavar="TICKER", help="Override default tickers")
    parser.add_argument("--report-only", action="store_true", help="Print accuracy report and exit")
    parser.add_argument("--bootstrap", action="store_true", help="Force full 5-year data refetch")
    args = parser.parse_args()

    tickers = [t.upper() for t in args.tickers] if args.tickers else config.TICKERS

    predictions.init_db()

    fill_actuals(tickers)

    if args.report_only:
        accuracy.print_report()
        return

    # Refresh price data
    for ticker in tickers:
        try:
            start = None if not args.bootstrap else None  # bootstrap logic handled by data.py
            if args.bootstrap:
                from datetime import timedelta
                start = str(date.today() - timedelta(days=5 * 365))
            df = data.fetch_and_store(ticker, start_date=start)
            print(f"[{date.today()}] Fetched {ticker}: {len(df)} rows")
        except Exception as exc:
            print(f"[{date.today()}] {ticker}: fetch error — {exc}")
            continue

    # Load model once
    print(f"[{date.today()}] Loading TimesFM model...")
    try:
        model = load_model()
    except Exception as exc:
        print(f"Failed to load model: {exc}")
        sys.exit(1)

    # Predict for each ticker
    for ticker in tickers:
        try:
            prices = data.load_prices(ticker, n_rows=config.CONTEXT_LEN)
            if len(prices) < 30:
                print(f"[{date.today()}] {ticker}: not enough data ({len(prices)} rows), skipping")
                continue

            context_end = prices.index[-1].strftime("%Y-%m-%d")
            context_last = float(prices["Close"].iloc[-1])
            predicted = predict_next_close(prices["Close"], model)

            from datetime import timedelta
            predicted_for = str(prices.index[-1].date() + timedelta(days=1))

            predictions.save_prediction(
                ticker=ticker,
                predicted_close=predicted,
                context_last_close=context_last,
                context_end_date=context_end,
                predicted_for_date=predicted_for,
            )
            print(
                f"[{date.today()}] {ticker} → predicted {predicted_for} close: ${predicted:.2f} "
                f"(last actual: ${context_last:.2f})"
            )
        except Exception as exc:
            print(f"[{date.today()}] {ticker}: prediction error — {exc}")

    accuracy.print_report()
    sync_to_supabase(tickers)


if __name__ == "__main__":
    main()
