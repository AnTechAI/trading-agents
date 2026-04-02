from langchain_core.tools import tool
from tradingagents.dataflows.interface import route_to_vendor

@tool
def get_news(ticker: str, start_date: str, end_date: str) -> str:
    """Fetch company-specific news articles."""
    return route_to_vendor("get_news", ticker, start_date, end_date)

@tool
def get_global_news(curr_date: str, look_back_days: int = 7, limit: int = 5) -> str:
    """Fetch global macroeconomic news (Fed, inflation, markets, etc.)."""
    return route_to_vendor("get_global_news", curr_date, look_back_days, limit)

@tool
def get_insider_transactions(ticker: str) -> str:
    """Fetch insider transaction data for a company."""
    return route_to_vendor("get_insider_transactions", ticker)