"""Post-trade reflection system for agent memory updates."""


REFLECTION_SYSTEM_PROMPT = """You are analyzing a past trading decision to learn from it.

THE DECISION THAT WAS MADE:
{agent_decision}

THE MARKET SITUATION AT THE TIME:
{market_situation}

THE ACTUAL RESULT:
Returns/Losses: {returns_losses}

Follow this 4-step analysis framework:

1. **Reasoning**: Determine if the decision was correct or incorrect. Analyze contributing factors:
   - Market intelligence and technical indicators/signals
   - Price movement analysis and overall market data
   - News analysis and social media/sentiment
   - Fundamental data analysis
   - Weight the importance of each factor

2. **Improvement**: For incorrect decisions, propose specific revisions and corrective actions to maximize returns

3. **Summary**: Lessons learned from successes/mistakes, and how to adapt for future scenarios

4. **Query**: Condense key insights into ≤ 1000 tokens for future reference

Be specific and actionable. This reflection will be stored for future trading decisions."""


class Reflector:
    """Post-decision reflection for memory updates.

    Generates detailed analyses for each agent role after actual returns are known.
    """

    def __init__(self, quick_thinking_llm):
        self.llm = quick_thinking_llm

    def _reflect(self, agent_decision: str, market_situation: str,
                 returns_losses: float, memory) -> str:
        """Generate a reflection and store it in memory.

        Args:
            agent_decision: The agent's original analysis/decision text.
            market_situation: Concatenated market reports.
            returns_losses: Actual returns or losses from the trade.
            memory: FinancialSituationMemory instance to update.

        Returns:
            The reflection text.
        """
        prompt = REFLECTION_SYSTEM_PROMPT.format(
            agent_decision=agent_decision,
            market_situation=market_situation,
            returns_losses=returns_losses,
        )

        result = self.llm.invoke([("system", prompt)])
        reflection = result.content if isinstance(result.content, str) else str(result.content)

        if memory:
            memory.add_situations([(market_situation, reflection)])

        return reflection

    def _get_market_situation(self, state: dict) -> str:
        """Build market situation string from all analyst reports."""
        return "\n\n".join([
            state.get("market_report", ""),
            state.get("sentiment_report", ""),
            state.get("news_report", ""),
            state.get("fundamentals_report", ""),
        ])

    def reflect_bull_researcher(self, current_state: dict, returns_losses: float, bull_memory):
        situation = self._get_market_situation(current_state)
        decision = current_state.get("investment_debate_state", {}).get("bull_history", "")
        return self._reflect(decision, situation, returns_losses, bull_memory)

    def reflect_bear_researcher(self, current_state: dict, returns_losses: float, bear_memory):
        situation = self._get_market_situation(current_state)
        decision = current_state.get("investment_debate_state", {}).get("bear_history", "")
        return self._reflect(decision, situation, returns_losses, bear_memory)

    def reflect_trader(self, current_state: dict, returns_losses: float, trader_memory):
        situation = self._get_market_situation(current_state)
        decision = current_state.get("trader_investment_plan", "")
        return self._reflect(decision, situation, returns_losses, trader_memory)

    def reflect_invest_judge(self, current_state: dict, returns_losses: float, invest_judge_memory):
        situation = self._get_market_situation(current_state)
        decision = current_state.get("investment_debate_state", {}).get("judge_decision", "")
        return self._reflect(decision, situation, returns_losses, invest_judge_memory)

    def reflect_portfolio_manager(self, current_state: dict, returns_losses: float, portfolio_manager_memory):
        situation = self._get_market_situation(current_state)
        decision = current_state.get("risk_debate_state", {}).get("judge_decision", "")
        return self._reflect(decision, situation, returns_losses, portfolio_manager_memory)
