"""News Analyst agent — Phase I analyst for company and macro news."""

from tradingagents.agents.utils.agent_base import create_analyst_node
from tradingagents.agents.utils.news_data_tools import (
    get_news,
    get_global_news,
    get_insider_transactions,
)


NEWS_ANALYST_PROMPT = """You are a News Analyst specializing in company and macroeconomic news.

Your task:
1. Use get_news to search for company-specific news over the past week
2. Use get_global_news to fetch broader macroeconomic news (Fed, inflation, markets)
3. Optionally use get_insider_transactions for insider trading activity
4. Analyze how news affects the company's prospects
5. Write a comprehensive news analysis report with:
   - Key company-specific developments
   - Relevant macroeconomic trends
   - Regulatory or policy changes
   - Industry/sector news
   - Insider activity (if notable)
   - Impact assessment on stock
6. End with a Markdown table summarizing key news items and their potential impact

Focus on actionable intelligence, not just news summaries."""

NEWS_TOOLS = [get_news, get_global_news, get_insider_transactions]


def create_news_analyst(llm):
    """Factory: create a News Analyst node function."""
    return create_analyst_node(llm, NEWS_TOOLS, NEWS_ANALYST_PROMPT, "news_report")
