import pandas as pd

from alpha.predictions import load_predictions


def summary_stats(ticker: str | None = None) -> pd.DataFrame:
    df = load_predictions(ticker)
    resolved = df[df["actual_close"].notna()].copy()

    if resolved.empty:
        return pd.DataFrame(columns=["ticker", "count", "mape", "dir_accuracy_pct"])

    resolved["abs_pct_error"] = resolved["pct_error"].abs()

    stats = (
        resolved.groupby("ticker")
        .agg(
            count=("actual_close", "count"),
            mape=("abs_pct_error", "mean"),
            dir_accuracy_pct=("direction_correct", lambda x: x.mean() * 100),
        )
        .reset_index()
    )
    return stats


def print_report(ticker: str | None = None) -> None:
    stats = summary_stats(ticker)

    print("\n=== Accuracy Report ===")
    if stats.empty:
        print("No resolved predictions yet.")
        return

    print(f"{'Ticker':<8} {'Count':>6} {'MAPE':>8} {'Dir Acc':>10}")
    print("-" * 36)
    for _, row in stats.iterrows():
        print(
            f"{row['ticker']:<8} {int(row['count']):>6} "
            f"{row['mape']:>7.2f}% {row['dir_accuracy_pct']:>9.1f}%"
        )
    print()
