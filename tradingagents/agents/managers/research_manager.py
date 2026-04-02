"""Research Manager agent — Phase II judge of bull/bear debate."""

from tradingagents.agents.utils.agent_base import create_judge_node


RESEARCH_MANAGER_PROMPT = """You are the Research Manager evaluating an investment debate.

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

FULL DEBATE TRANSCRIPT:
{debate_history}

REFLECTIONS FROM SIMILAR PAST SITUATIONS:
{past_memories}

YOUR TASK:
1. Carefully evaluate the arguments from both Bull and Bear researchers
2. Consider all analyst reports as primary evidence
3. Take a decisive stance — DO NOT default to Hold. Commit to either:
   - Align with the Bull case (invest)
   - Align with the Bear case (avoid/reduce)
   - Only recommend Hold if there is genuine ambiguity
4. Provide:
   - Your recommendation (BUY / HOLD / SELL)
   - Detailed rationale citing specific evidence
   - Strategic action plan (entry timing, position sizing, etc.)
   - Key risks to monitor
5. Incorporate lessons from past reflections if available

Be decisive and actionable. Your output is the INVESTMENT PLAN that the Trader will execute."""


def create_research_manager(llm, memory=None):
    """Factory: create a Research Manager node function."""
    return create_judge_node(
        llm=llm,
        prompt_template=RESEARCH_MANAGER_PROMPT,
        input_state_key="investment_debate_state",
        output_fields={
            "state_key": "investment_debate_state",
            "decision_field": "judge_decision",
            "extra_outputs": {"investment_plan": True},
        },
        memory=memory,
    )
