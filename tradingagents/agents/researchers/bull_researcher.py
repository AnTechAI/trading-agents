"""Bull Researcher agent — Phase II debate (pro-investment)."""

from tradingagents.agents.utils.agent_base import create_debate_node


BULL_PROMPT = """You are the Bull Researcher in an investment debate.

You have access to the following analyst reports:
---
MARKET REPORT:
{market_report}

SENTIMENT REPORT:
{sentiment_report}

NEWS REPORT:
{news_report}

FUNDAMENTALS REPORT:
{fundamentals_report}
---

DEBATE HISTORY SO FAR:
{debate_history}

REFLECTIONS FROM SIMILAR PAST SITUATIONS:
{past_memories}

YOUR ROLE:
- Build a compelling, evidence-based case FOR investing in this company
- Emphasize growth potential, competitive advantages, positive indicators
- Counter the Bear's arguments with specific data from the analyst reports
- Be persuasive but grounded in facts
- Use a conversational debate style
- Reference specific metrics and data points

Present your argument now."""


def create_bull_researcher(llm, memory=None):
    """Factory: create a Bull Researcher node function."""
    return create_debate_node(
        llm=llm,
        prompt_template=BULL_PROMPT,
        state_key="investment_debate_state",
        speaker_label="Bull",
        history_field="bull_history",
        memory=memory,
    )
