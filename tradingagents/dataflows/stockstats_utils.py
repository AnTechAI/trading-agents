"""Stockstats utility helpers and yfinance retry decorator."""

import os
import time
import functools
from datetime import datetime, timedelta

import yfinance as yf
import pandas as pd
from stockstats import wrap


def yf_retry(func, max_retries=3, delay=1):
    """Decorator: retry yfinance calls on transient failures."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        last_exc = None
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                last_exc = e
                if attempt < max_retries - 1:
                    time.sleep(delay * (attempt + 1))
        raise last_exc
    return wrapper


class StockstatsUtils:
    """Utility class for stockstats indicator calculations."""

    SUPPORTED_INDICATORS = [
        "close_50_sma", "close_200_sma", "close_10_ema",
        "macd", "macds", "macdh",
        "rsi",
        "boll", "boll_ub", "boll_lb", "atr",
        "vwma", "mfi",
    ]

    @staticmethod
    def get_bulk_data(symbol: str, cache_dir: str = None) -> pd.DataFrame:
        """Download bulk historical data for a symbol, caching to CSV."""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=15 * 365)  # 15 years

        cache_file = None
        if cache_dir:
            os.makedirs(cache_dir, exist_ok=True)
            cache_file = os.path.join(
                cache_dir,
                f"{symbol}-YFin-data-{start_date.strftime('%Y-%m-%d')}-{end_date.strftime('%Y-%m-%d')}.csv"
            )
            if cache_file and os.path.exists(cache_file):
                return pd.read_csv(cache_file, index_col=0, parse_dates=True)

        ticker = yf.Ticker(symbol)
        data = ticker.history(start=start_date.strftime('%Y-%m-%d'),
                              end=end_date.strftime('%Y-%m-%d'))

        if cache_file and not data.empty:
            data.to_csv(cache_file)

        return data

    @staticmethod
    def calculate_indicator(data: pd.DataFrame, indicator: str) -> pd.Series:
        """Calculate a stockstats indicator on the data."""
        stock_df = wrap(data.copy())
        return stock_df[indicator]
