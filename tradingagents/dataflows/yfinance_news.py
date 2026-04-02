"""yfinance news implementations — company-specific and global macro news."""

from datetime import datetime, timedelta

import yfinance as yf

from tradingagents.dataflows.stockstats_utils import yf_retry


@yf_retry
def get_news_yfinance(ticker: str, start_date: str, end_date: str) -> str:
    """Fetch company-specific news via yfinance.

    Args:
        ticker: Stock ticker or search query.
        start_date: Start date (YYYY-MM-DD).
        end_date: End date (YYYY-MM-DD).

    Returns:
        Formatted string of news articles.
    """
    t = yf.Ticker(ticker)

    try:
        news = t.get_news(count=20)
    except Exception:
        news = getattr(t, "news", None) or []

    if not news:
        return f"No news found for {ticker} between {start_date} and {end_date}"

    # Parse dates for filtering
    try:
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    except (ValueError, TypeError):
        start_dt = None
        end_dt = None

    articles = []
    for item in news:
        # Handle different yfinance news formats
        if isinstance(item, dict):
            title = item.get("title", item.get("content", {}).get("title", "No title"))
            summary = item.get("summary", item.get("content", {}).get("summary", ""))
            pub_date = item.get("published", item.get("providerPublishTime", ""))
            link = item.get("link", item.get("content", {}).get("canonicalUrl", {}).get("url", ""))
        else:
            continue

        articles.append(
            f"**{title}**\n"
            f"Date: {pub_date}\n"
            f"Summary: {summary}\n"
            f"URL: {link}\n"
        )

    if not articles:
        return f"No news found for {ticker} between {start_date} and {end_date}"

    header = f"# Company News for {ticker} ({start_date} to {end_date})\n\n"
    return header + "\n---\n".join(articles[:10])


@yf_retry
def get_global_news_yfinance(curr_date: str, look_back_days: int = 7, limit: int = 5) -> str:
    """Fetch global macroeconomic news via yfinance Search.

    Searches for macro-level news using 4 queries, deduplicates results.
    """
    queries = [
        "federal reserve interest rates economy",
        "stock market outlook inflation",
        "global markets GDP growth",
        "treasury bonds yield curve recession",
    ]

    seen_titles = set()
    all_articles = []

    for query in queries:
        try:
            search = yf.Search(query, news_count=limit)
            news = getattr(search, "news", []) or []
        except Exception:
            continue

        for item in news:
            if isinstance(item, dict):
                title = item.get("title", "")
                if title and title not in seen_titles:
                    seen_titles.add(title)
                    summary = item.get("summary", "")
                    pub_date = item.get("published", "")
                    link = item.get("link", "")
                    all_articles.append(
                        f"**{title}**\n"
                        f"Date: {pub_date}\n"
                        f"Summary: {summary}\n"
                        f"URL: {link}\n"
                    )

    if not all_articles:
        return f"No global macro news found for the past {look_back_days} days"

    header = f"# Global Macro News ({look_back_days}d lookback from {curr_date})\n\n"
    return header + "\n---\n".join(all_articles[:limit * 2])
