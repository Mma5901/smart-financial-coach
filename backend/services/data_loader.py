# Loads and normalizes demo transaction data from CSV.
import pandas as pd
from pathlib import Path


DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "transactions.csv"


def load_transactions() -> pd.DataFrame:
    """Load demo transactions from CSV and ensure consistent types."""
    # Keeping data local ensures the demo is safe and deterministic.
    transactions = pd.read_csv(DATA_PATH)
    transactions["date"] = pd.to_datetime(transactions["date"])
    transactions["amount"] = transactions["amount"].astype(float)
    return transactions
