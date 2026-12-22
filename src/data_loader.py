import os
import pandas as pd
from dotenv import load_dotenv
from entsoe import EntsoePandasClient


def download_prices(zone: str, year: int, out_path: str) -> pd.Series:
    """Download hourly day-ahead prices from ENTSO-E and save them as CSV."""
    load_dotenv()
    api_key = os.getenv("ENTSOE_API_KEY")
    if not api_key:
        raise RuntimeError("ENTSOE_API_KEY not found. Check your .env file.")

    client = EntsoePandasClient(api_key=api_key)
    start = pd.Timestamp(f"{year}-01-01", tz="Europe/Zurich")
    end = pd.Timestamp(f"{year + 1}-01-01", tz="Europe/Zurich")

    prices = client.query_day_ahead_prices(zone, start=start, end=end)
    prices = prices.loc[:f"{year}-12-31 23:00"]
    prices.to_csv(out_path)
    return prices


def load_saved_prices(path: str) -> pd.Series:
    """Load a CSV written by download_prices, as an hourly Zurich-time series."""
    s = pd.read_csv(path, index_col=0).iloc[:, 0]
    s.index = pd.to_datetime(s.index, utc=True).tz_convert("Europe/Zurich")
    return s.sort_index().resample("h").mean()