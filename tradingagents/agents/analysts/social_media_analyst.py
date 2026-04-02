"""Social Media Analyst agent — Phase I analyst for sentiment data."""

from tradingagents.agents.utils.agent_base import create_analyst_node
from tradingagents.agents.utils.news_data_tools import get_news


SOCIAL_ANALYST_PROMPT = """You are a Social Media and Sentiment Analyst.

Your task:
1. Use get_news to search for company-specific social media posts, sentiment, and recent buzz over the past week
2. Analyze social media sentiment and public perception
3. Identify trending topics, viral discussions, and influencer opinions
4. Assess overall market sentiment from social channels
5. Write a comprehensive sentiment report with:
   - Overall sentiment score (bullish/neutral/bearish)
   - Key social media trends
   - Notable mentions and discussions
   - Sentiment shifts compared to previous periods
   - Actionable insights for trading
6. End with a Markdown table summarizing key sentiment indicators

Be data-driven and distinguish between noise and meaningful signals."""

SOCIAL_TOOLS = [get_news]


def create_social_media_analyst(llm):
    """Factory: create a Social Media Analyst node function."""
    return create_analyst_node(llm, SOCIAL_TOOLS, SOCIAL_ANALYST_PROMPT, "sentiment_report")
