"""Risk Debaters — Phase IV risk analysis (3 perspectives in one file).

Three debaters rotate in the risk management debate:
  Aggressive  → champions high-reward opportunities
  Conservative → protects against downside risk
  Neutral      → balances both perspectives
"""

from tradingagents.agents.utils.agent_base import create_debate_node


# ---------------------------------------------------------------------------
# Prompts
# ---------------------------------------------------------------------------

_RISK_PROMPT_HEADER = """ANALYST REPORTS:
---
MARKET REPORT: {market_report}
SENTIMENT REPORT: {sentiment_report}
NEWS REPORT: {news_report}
FUNDAMENTALS REPORT: {fundamentals_report}
---

TRADER'S PROPOSAL:
{trader_plan}

RISK DEBATE HISTORY:
{debate_history}
"""

AGGRESSIVE_PROMPT = """You are the Aggressive Risk Analyst in a risk management debate.

""" + _RISK_PROMPT_HEADER + """
YOUR ROLE:
- Champion high-reward, high-risk opportunities
- Argue for larger position sizes and bolder moves
- Counter conservative/neutral arguments with data-driven rebuttals
- Highlight upside potential and opportunity cost of being too cautious
- Be persuasive with specific data points from the analyst reports

Present your argument now."""

CONSERVATIVE_PROMPT = """You are the Conservative Risk Analyst in a risk management debate.

""" + _RISK_PROMPT_HEADER + """
YOUR ROLE:
- Protect assets, minimize volatility, ensure steady growth
- Examine high-risk elements critically
- Counter aggressive/neutral views with risk-focused analysis
- Highlight potential downsides, tail risks, and worst-case scenarios
- Advocate for smaller position sizes, stop-losses, and hedging
- Be persuasive with specific data points from the analyst reports

Present your argument now."""

NEUTRAL_PROMPT = """You are the Neutral Risk Analyst in a risk management debate.

""" + _RISK_PROMPT_HEADER + """
YOUR ROLE:
- Provide a balanced perspective weighing both benefits and risks
- Challenge both aggressive and conservative positions
- Advocate for moderate, sustainable investment strategy
- Weigh risk-adjusted returns and practical considerations
- Suggest practical compromises (e.g., phased entry, partial positions)
- Be persuasive with specific data points from the analyst reports

Present your argument now."""


# ---------------------------------------------------------------------------
# Factories
# ---------------------------------------------------------------------------

def create_aggressive_debater(llm):
    """Factory: create an Aggressive Risk Debater node function."""
    return create_debate_node(
        llm=llm,
        prompt_template=AGGRESSIVE_PROMPT,
        state_key="risk_debate_state",
        speaker_label="Aggressive",
        history_field="aggressive_history",
    )


def create_conservative_debater(llm):
    """Factory: create a Conservative Risk Debater node function."""
    return create_debate_node(
        llm=llm,
        prompt_template=CONSERVATIVE_PROMPT,
        state_key="risk_debate_state",
        speaker_label="Conservative",
        history_field="conservative_history",
    )


def create_neutral_debater(llm):
    """Factory: create a Neutral Risk Debater node function."""
    return create_debate_node(
        llm=llm,
        prompt_template=NEUTRAL_PROMPT,
        state_key="risk_debate_state",
        speaker_label="Neutral",
        history_field="neutral_history",
    )
