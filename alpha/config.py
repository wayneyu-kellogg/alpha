from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent

DATA_DIR = PROJECT_ROOT / "data"
PRICES_DIR = DATA_DIR / "prices"
DB_PATH = DATA_DIR / "predictions.db"
LOGS_DIR = PROJECT_ROOT / "logs"

TICKERS: list[str] = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "QQQ", "SPY", "VOO"]

MODEL_REPO = "google/timesfm-2.5-200m-pytorch"
CONTEXT_LEN = 512
HORIZON = 1
