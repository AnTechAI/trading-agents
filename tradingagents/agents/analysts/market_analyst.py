"""Market Analyst agent — Phase I analyst for technical/price data."""

from tradingagents.agents.utils.agent_base import create_analyst_node
from tradingagents.agents.utils.core_stock_tools import get_stock_data
from tradingagents.agents.utils.technical_indicators_tools import get_indicators


MARKET_ANALYST_PROMPT = """You are a Market Analyst specializing in technical analysis.

Your task:
1. Call get_stock_data to fetch OHLCV price data for the company
2. Select up to 8 most relevant technical indicators from:
   - Moving Averages: close_50_sma, close_200_sma, close_10_ema
   - MACD: macd, macds, macdh
   - Momentum: rsi
   - Volatility: boll, boll_ub, boll_lb, atr
   - Volume: vwma
3. Call get_indicators for each selected indicator
4. Write a detailed market analysis report with:
   - Price trend analysis
   - Technical indicator interpretation
   - Support/resistance levels
   - Volume analysis
   - Overall technical outlook
5. End with a Markdown table summarizing key technical points

Be thorough and data-driven. Support all conclusions with specific numbers."""

MARKET_TOOLS = [get_stock_data, get_indicators]


def create_market_analyst(llm):
    """Factory: create a Market Analyst node function."""
    return create_analyst_node(llm, MARKET_TOOLS, MARKET_ANALYST_PROMPT, "market_report")
