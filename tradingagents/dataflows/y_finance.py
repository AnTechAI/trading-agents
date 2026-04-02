"""yfinance data implementations — OHLCV, indicators, fundamentals."""

from datetime import datetime, timedelta

import yfinance as yf
import pandas as pd

from tradingagents.dataflows.config import get_config
from tradingagents.dataflows.stockstats_utils import StockstatsUtils, yf_retry


@yf_retry
def get_YFin_data_online(symbol: str, start_date: str, end_date: str) -> str:
    """Fetch OHLCV data via yfinance.

    Returns CSV string with header comment.
    """
    ticker = yf.Ticker(symbol)
    data = ticker.history(start=start_date, end=end_date)

    if data.empty:
        return f"No data available for {symbol} from {start_date} to {end_date}"

    # Round numeric columns and strip timezone
    data.index = data.index.tz_localize(None) if data.index.tz else data.index
    for col in data.select_dtypes(include=["float64"]).columns:
        data[col] = data[col].round(2)

    header = f"# Stock data for {symbol} from {start_date} to {end_date}\n"
    return header + data.to_csv()


def _get_stock_stats_bulk(symbol: str, indicator: str, curr_date: str, look_back_days: int) -> str:
    """Bulk path: download full history, cache, then calculate indicator."""
    config = get_config()
    cache_dir = config.get("data_cache_dir", "")

    data = StockstatsUtils.get_bulk_data(symbol, cache_dir)
    if data.empty:
        return f"No data for {symbol}"

    indicator_series = StockstatsUtils.calculate_indicator(data, indicator)

    # Filter to window
    end_dt = datetime.strptime(curr_date, "%Y-%m-%d")
    start_dt = end_dt - timedelta(days=look_back_days)

    mask = (indicator_series.index >= pd.Timestamp(start_dt)) & \
           (indicator_series.index <= pd.Timestamp(end_dt))
    window = indicator_series[mask]

    if window.empty:
        return f"No {indicator} data for {symbol} in the specified window"

    result = f"# {indicator} for {symbol} ({look_back_days}d window ending {curr_date})\n"
    result += window.to_csv(header=True)
    return result


def get_stockstats_indicator(symbol: str, indicator: str, curr_date: str, look_back_days: int = 30) -> str:
    """Get a single stockstats indicator for a symbol."""
    try:
        return _get_stock_stats_bulk(symbol, indicator, curr_date, look_back_days)
    except Exception as e:
        return f"Error calculating {indicator} for {symbol}: {str(e)}"


def get_stock_stats_indicators_window(symbol: str, indicator: str, curr_date: str, look_back_days: int = 30) -> str:
    """Get technical indicator data — entry point for vendor routing."""
    return get_stockstats_indicator(symbol, indicator, curr_date, look_back_days)


# --- Fundamental data functions ---

@yf_retry
def get_fundamentals(ticker: str, curr_date: str = "") -> str:
    """Fetch fundamental metrics via yfinance.info."""
    t = yf.Ticker(ticker)
    info = t.info

    if not info:
        return f"No fundamental data available for {ticker}"

    keys = [
        "trailingPE", "forwardPE", "trailingEps", "forwardEps",
        "priceToBook", "priceToSalesTrailing12Months",
        "marketCap", "enterpriseValue", "enterpriseToRevenue", "enterpriseToEbitda",
        "profitMargins", "grossMargins", "operatingMargins", "ebitdaMargins",
        "returnOnEquity", "returnOnAssets",
        "revenueGrowth", "earningsGrowth", "earningsQuarterlyGrowth",
        "totalRevenue", "totalDebt", "totalCash",
        "currentRatio", "quickRatio", "debtToEquity",
        "dividendYield", "payoutRatio",
    ]

    lines = [f"# Fundamentals for {ticker}"]
    for key in keys:
        value = info.get(key, "N/A")
        lines.append(f"{key}: {value}")

    return "\n".join(lines)


@yf_retry
def get_balance_sheet(ticker: str, freq: str = "quarterly", curr_date: str = "") -> str:
    """Fetch balance sheet data."""
    t = yf.Ticker(ticker)
    if freq == "quarterly":
        data = t.quarterly_balance_sheet
    else:
        data = t.balance_sheet

    if data is None or data.empty:
        return f"No balance sheet data for {ticker}"

    return f"# Balance Sheet ({freq}) for {ticker}\n" + data.to_csv()


@yf_retry
def get_cashflow(ticker: str, freq: str = "quarterly", curr_date: str = "") -> str:
    """Fetch cash flow statement."""
    t = yf.Ticker(ticker)
    if freq == "quarterly":
        data = t.quarterly_cashflow
    else:
        data = t.cashflow

    if data is None or data.empty:
        return f"No cash flow data for {ticker}"

    return f"# Cash Flow ({freq}) for {ticker}\n" + data.to_csv()


@yf_retry
def get_income_statement(ticker: str, freq: str = "quarterly", curr_date: str = "") -> str:
    """Fetch income statement."""
    t = yf.Ticker(ticker)
    if freq == "quarterly":
        data = t.quarterly_income_stmt
    else:
        data = t.income_stmt

    if data is None or data.empty:
        return f"No income statement data for {ticker}"

    return f"# Income Statement ({freq}) for {ticker}\n" + data.to_csv()


@yf_retry
def get_insider_transactions(ticker: str) -> str:
    """Fetch insider transaction data."""
    t = yf.Ticker(ticker)
    data = t.insider_transactions

    if data is None or data.empty:
        return f"No insider transaction data for {ticker}"

    return f"# Insider Transactions for {ticker}\n" + data.to_csv(index=False)
