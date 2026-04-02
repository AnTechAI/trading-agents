from typing import TypedDict
from langgraph.graph import MessagesState

class InvestDebateState(TypedDict):
    """State for Bull ↔ Bear debate."""
    bull_history: str
    bear_history: str
    history: str           # Combined transcript
    current_response: str  # Used for routing: starts with "Bull" or "Bear"
    judge_decision: str
    count: int             # Increments each turn → terminates at 2 * max_rounds

class RiskDebateState(TypedDict):
    """State for 3-way risk debate (Aggressive ↔ Conservative ↔ Neutral)."""
    aggressive_history: str
    conservative_history: str
    neutral_history: str
    history: str
    latest_speaker: str    # "Aggressive" | "Conservative" | "Neutral"
    current_aggressive_response: str
    current_conservative_response: str
    current_neutral_response: str
    judge_decision: str
    count: int             # Terminates at 3 * max_rounds

class AgentState(MessagesState):
    company_of_interest: str
    trade_date: str
    sender: str

    # Phase I outputs — each analyst writes to its own field
    market_report: str
    sentiment_report: str
    news_report: str
    fundamentals_report: str

    # Phase II
    investment_debate_state: InvestDebateState
    investment_plan: str

    # Phase III
    trader_investment_plan: str

    # Phase IV-V
    risk_debate_state: RiskDebateState
    final_trade_decision: str