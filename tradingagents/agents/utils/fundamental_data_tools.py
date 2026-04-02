from langchain_core.tools import tool
from tradingagents.dataflows.interface import route_to_vendor

@tool
def get_fundamentals(ticker: str, curr_date: str) -> str:
    """Fetch company fundamental information including PE ratio, EPS, margins, and more."""
    return route_to_vendor("get_fundamentals", ticker, curr_date)

@tool
def get_balance_sheet(ticker: str, freq: str = "quarterly", curr_date: str = "") -> str:
    """Fetch company balance sheet data."""
    return route_to_vendor("get_balance_sheet", ticker, freq, curr_date)

@tool
def get_cashflow(ticker: str, freq: str = "quarterly", curr_date: str = "") -> str:
    """Fetch company cash flow statement."""
    return route_to_vendor("get_cashflow", ticker, freq, curr_date)

@tool
def get_income_statement(ticker: str, freq: str = "quarterly", curr_date: str = "") -> str:
    """Fetch company income statement."""
    return route_to_vendor("get_income_statement", ticker, freq, curr_date)