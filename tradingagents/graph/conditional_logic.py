"""Conditional logic for graph edge routing decisions."""


class ConditionalLogic:
    """Edge routing decisions for analyst tool loops and debate termination."""

    def __init__(self, config: dict):
        self.max_debate_rounds = config.get("max_debate_rounds", 1)
        self.max_risk_discuss_rounds = config.get("max_risk_discuss_rounds", 1)


    def _should_continue_analyst(self, state, tools_node: str, clear_node: str) -> str:
        """Generic analyst tool loop check."""
        messages = state.get("messages", [])
        if messages:
            last_message = messages[-1]
            if hasattr(last_message, "tool_calls") and last_message.tool_calls:
                return tools_node
        return clear_node

    def should_continue_market(self, state) -> str:
        return self._should_continue_analyst(state, "tools_market", "Msg Clear Market")

    def should_continue_social(self, state) -> str:
        return self._should_continue_analyst(state, "tools_social", "Msg Clear Social")

    def should_continue_news(self, state) -> str:
        return self._should_continue_analyst(state, "tools_news", "Msg Clear News")

    def should_continue_fundamentals(self, state) -> str:
        return self._should_continue_analyst(state, "tools_fundamentals", "Msg Clear Fundamentals")

    # --- Investment debate routing ---

    def should_continue_debate(self, state) -> str:
        """Route bull/bear debate: continue or send to Research Manager.

        Terminates when count >= 2 * max_debate_rounds.
        """
        debate_state = state.get("investment_debate_state", {})
        count = debate_state.get("count", 0)
        current_response = debate_state.get("current_response", "")

        if count >= 2 * self.max_debate_rounds:
            return "Research Manager"

        if current_response.startswith("Bull"):
            return "Bear Researcher"
        return "Bull Researcher"

    # --- Risk debate routing ---

    def should_continue_risk_analysis(self, state) -> str:
        """Route 3-way risk debate: continue rotation or send to Portfolio Manager.

        Terminates when count >= 3 * max_risk_discuss_rounds.
        """
        risk_state = state.get("risk_debate_state", {})
        count = risk_state.get("count", 0)
        latest_speaker = risk_state.get("latest_speaker", "")

        if count >= 3 * self.max_risk_discuss_rounds:
            return "Portfolio Manager"

        if latest_speaker == "Aggressive":
            return "Conservative Analyst"
        if latest_speaker == "Conservative":
            return "Neutral Analyst"
        return "Aggressive Analyst"
