from langchain_core.tools import tool
from tradingagents.dataflows.interface import route_to_vendor

@tool
def get_stock_data(symbol: str, start_date: str, end_date: str) -> str:
    """Fetch OHLCV stock data for a given symbol and date range."""
    return route_to_vendor("get_stock_data", symbol, start_date, end_date)