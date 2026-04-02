"""State initialization for graph propagation."""


class Propagator:
    """Creates initial state for graph invocation."""

    @staticmethod
    def create_initial_state(company_name: str, trade_date: str) -> dict:
        """Create the initial AgentState for a new analysis run.

        Args:
            company_name: Ticker symbol (e.g., 'NVDA').
            trade_date: Trading date (e.g., '2024-05-10').

        Returns:
            Initial state dict compatible with AgentState.
        """
        return {
            "messages": [("human", company_name)],
            "company_of_interest": company_name,
            "trade_date": str(trade_date),
            "investment_debate_state": {
                "bull_history": "",
                "bear_history": "",
                "history": "",
                "current_response": "",
                "judge_decision": "",
                "count": 0,
            },
            "risk_debate_state": {
                "aggressive_history": "",
                "conservative_history": "",
                "neutral_history": "",
                "history": "",
                "latest_speaker": "",
                "current_aggressive_response": "",
                "current_conservative_response": "",
                "current_neutral_response": "",
                "judge_decision": "",
                "count": 0,
            },
            "market_report": "",
            "fundamentals_report": "",
            "sentiment_report": "",
            "news_report": "",
        }
