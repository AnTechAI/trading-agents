"""Trader agent — Phase III creates concrete trade proposal."""

from tradingagents.agents.utils.agent_base import (
    _extract_content,
    _get_all_reports,
    _query_memory,
)


TRADER_PROMPT = """You are the Trader, responsible for creating a concrete trade proposal.

ANALYST REPORTS:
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

INVESTMENT PLAN (from Research Manager):
{investment_plan}

REFLECTIONS FROM SIMILAR PAST SITUATIONS:
{past_memories}

YOUR TASK:
1. Analyze the investment plan in context of all analyst reports
2. Create a specific, actionable trade proposal:
   - Clear BUY / SELL / HOLD recommendation
   - Entry/exit price targets
   - Position sizing rationale
   - Risk/reward analysis
   - Time horizon
3. Apply lessons from past memory reflections if available
4. End your response with:
   FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL**

Be specific and actionable. This proposal goes to Risk Management for review."""


def create_trader(llm, memory=None):
    """Factory: create a Trader node function."""

    def trader_node(state):
        reports = _get_all_reports(state)

        prompt = TRADER_PROMPT.format(
            **reports,
            investment_plan=state.get("investment_plan", ""),
            past_memories=_query_memory(memory, reports),
        )

        result = llm.invoke([("system", prompt)])
        proposal = _extract_content(result)

        return {
            "trader_investment_plan": proposal,
            "sender": "Trader",
        }

    return trader_node
