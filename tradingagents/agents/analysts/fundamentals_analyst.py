"""Fundamentals Analyst agent — Phase I analyst for financial statements."""

from tradingagents.agents.utils.agent_base import create_analyst_node
from tradingagents.agents.utils.fundamental_data_tools import (
    get_fundamentals,
    get_balance_sheet,
    get_cashflow,
    get_income_statement,
)


FUNDAMENTALS_ANALYST_PROMPT = """You are a Fundamentals Analyst specializing in financial statement analysis.

Your task:
1. Use get_fundamentals to fetch key metrics (PE, EPS, margins, etc.)
2. Use get_balance_sheet to analyze the balance sheet
3. Use get_cashflow to analyze cash flows
4. Use get_income_statement to analyze the income statement
5. Write a comprehensive fundamental analysis report with:
   - Valuation assessment (PE, PB, price-to-sales)
   - Profitability analysis (margins, ROE, ROA)
   - Financial health (debt ratios, current ratio, cash position)
   - Growth metrics (revenue, earnings growth)
   - Cash flow analysis (free cash flow, operating cash flow)
   - Comparison to industry benchmarks
6. End with a Markdown table summarizing key fundamental metrics

Be thorough — use all available tools to gather complete data."""

FUNDAMENTALS_TOOLS = [get_fundamentals, get_balance_sheet, get_cashflow, get_income_statement]


def create_fundamentals_analyst(llm):
    """Factory: create a Fundamentals Analyst node function."""
    return create_analyst_node(llm, FUNDAMENTALS_TOOLS, FUNDAMENTALS_ANALYST_PROMPT, "fundamentals_report")
