"""LangChain tools for technical indicators."""

from langchain_core.tools import tool

from tradingagents.dataflows.interface import route_to_vendor


@tool
def get_indicators(symbol: str, indicator: str, curr_date: str, look_back_days: int = 30) -> str:
    """Fetch technical indicator data for a stock.

    Supported indicators: close_50_sma, close_200_sma, close_10_ema,
    macd, macds, macdh, rsi, boll, boll_ub, boll_lb, atr, vwma, mfi.

    Args:
        symbol: Stock ticker symbol (e.g., 'NVDA').
        indicator: Indicator name or comma-separated list.
        curr_date: Current date in YYYY-MM-DD format.
        look_back_days: Number of days to look back (default 30).

    Returns:
        String with indicator values.
    """
    # Auto-split comma-separated indicator lists from LLM
    indicators = [ind.strip() for ind in indicator.split(",")]
    results = []
    for ind in indicators:
        result = route_to_vendor("get_indicators", symbol, ind, curr_date, look_back_days)
        results.append(result)
    return "\n\n".join(results)
