"""Data interface — routes tool calls to yfinance implementations."""

from tradingagents.dataflows import y_finance as yf_impl
from tradingagents.dataflows import yfinance_news as yf_news


# Method → implementation function
_METHODS = {
    "get_stock_data": yf_impl.get_YFin_data_online,
    "get_indicators": yf_impl.get_stock_stats_indicators_window,
    "get_fundamentals": yf_impl.get_fundamentals,
    "get_balance_sheet": yf_impl.get_balance_sheet,
    "get_cashflow": yf_impl.get_cashflow,
    "get_income_statement": yf_impl.get_income_statement,
    "get_news": yf_news.get_news_yfinance,
    "get_global_news": yf_news.get_global_news_yfinance,
    "get_insider_transactions": yf_impl.get_insider_transactions,
}


def route_to_vendor(method: str, *args, **kwargs) -> str:
    """Route a tool call to the yfinance implementation.

    Args:
        method: The method name (e.g., 'get_stock_data').
        *args: Positional arguments for the method.
        **kwargs: Keyword arguments for the method.

    Returns:
        String result from the yfinance implementation.
    """
    if method not in _METHODS:
        return f"Unknown method: {method}"

    try:
        return _METHODS[method](*args, **kwargs)
    except Exception as e:
        return f"Error in {method}: {str(e)}"
