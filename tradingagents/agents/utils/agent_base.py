"""Base factories for agent nodes — eliminates boilerplate across agents.

Three patterns cover all 11 agents:
  1. create_analyst_node  — tool-calling analysts (Phase I)
  2. create_debate_node   — debate participants (Phase II & IV)
  3. create_judge_node    — manager/judge agents (Phase III & V)
"""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from tradingagents.agents.utils.agent_utils import (
    ANALYST_SYSTEM_WRAPPER,
    build_instrument_context,
)


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _extract_content(result) -> str:
    """Safely extract string content from an LLM result."""
    return result.content if isinstance(result.content, str) else str(result.content)


def _get_all_reports(state: dict) -> dict:
    """Extract the 4 analyst reports from state."""
    return {
        "market_report": state.get("market_report", ""),
        "sentiment_report": state.get("sentiment_report", ""),
        "news_report": state.get("news_report", ""),
        "fundamentals_report": state.get("fundamentals_report", ""),
    }


def _query_memory(memory, reports: dict, n_matches: int = 2) -> str:
    """Query memory for similar past situations, return formatted string."""
    if not memory:
        return "No prior reflections available."

    situation = "\n\n".join(reports.values())
    matches = memory.get_memories(situation, n_matches=n_matches)
    if not matches:
        return "No prior reflections available."

    return "\n\n".join(m["recommendation"] for m in matches)


# ---------------------------------------------------------------------------
# Pattern 1: Analyst nodes (tool-calling, Phase I)
# ---------------------------------------------------------------------------

def create_analyst_node(llm, tools: list, system_prompt: str, report_key: str):
    """Generic factory for tool-calling analyst nodes.

    Args:
        llm:           LLM instance for this analyst role.
        tools:         List of LangChain tools the analyst can call.
        system_prompt: The analyst's specific system prompt.
        report_key:    State key to write the final report to
                       (e.g., 'market_report', 'news_report').

    Returns:
        A callable node function for LangGraph.
    """
    tool_names = ", ".join(t.name for t in tools)

    def analyst_node(state):
        trade_date = state.get("trade_date", "")
        ticker = state.get("company_of_interest", "")

        system_message = ANALYST_SYSTEM_WRAPPER.format(
            tool_names=tool_names,
            system_message=system_prompt,
            current_date=trade_date,
            instrument_context=build_instrument_context(ticker),
        )

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_message),
            MessagesPlaceholder(variable_name="messages"),
        ])

        chain = prompt | llm.bind_tools(tools)
        result = chain.invoke({"messages": state["messages"]})

        # Only capture report when tool loop is done
        report = ""
        if not result.tool_calls:
            report = _extract_content(result)

        return {
            "messages": [result],
            report_key: report if report else state.get(report_key, ""),
        }

    return analyst_node

# ---------------------------------------------------------------------------
# Pattern 2: Debate nodes (Phase II bull/bear, Phase IV risk)
# ---------------------------------------------------------------------------

def create_debate_node(
    llm,
    prompt_template: str,
    state_key: str,
    speaker_label: str,
    history_field: str,
    memory=None,
):
    """Generic factory for debate participant nodes.

    Args:
        llm:             LLM instance for this debater role.
        prompt_template: Prompt with {market_report}, {sentiment_report},
                         {news_report}, {fundamentals_report}, {debate_history},
                         and optionally {past_memories}, {trader_plan}.
        state_key:       Top-level state key ('investment_debate_state' or 'risk_debate_state').
        speaker_label:   Label for this speaker (e.g., 'Bull', 'Aggressive').
        history_field:   Sub-key for this speaker's history
                         (e.g., 'bull_history', 'aggressive_history').
        memory:          Optional FinancialSituationMemory instance.

    Returns:
        A callable node function for LangGraph.
    """
    def debate_node(state):
        reports = _get_all_reports(state)
        debate_state = state.get(state_key, {})
        history = debate_state.get("history", "")
        own_history = debate_state.get(history_field, "")
        count = debate_state.get("count", 0)

        # Build format kwargs
        fmt = {
            **reports,
            "debate_history": history,
            "past_memories": _query_memory(memory, reports),
            "trader_plan": state.get("trader_investment_plan", ""),
        }

        prompt = prompt_template.format(**fmt)
        result = llm.invoke([("system", prompt)])
        argument = _extract_content(result)
        labeled = f"{speaker_label} Analyst: {argument}"

        new_state = {
            **debate_state,
            "history": history + "\n" + labeled,
            history_field: own_history + "\n" + argument,
            "count": count + 1,
        }

        # Investment debate uses 'current_response' for routing
        if state_key == "investment_debate_state":
            new_state["current_response"] = labeled

        # Risk debate uses 'latest_speaker' and per-speaker current response
        if state_key == "risk_debate_state":
            new_state["latest_speaker"] = speaker_label
            new_state[f"current_{speaker_label.lower()}_response"] = argument

        return {state_key: new_state}

    return debate_node


# ---------------------------------------------------------------------------
# Pattern 3: Judge / manager nodes (Phase III & V)
# ---------------------------------------------------------------------------

def create_judge_node(
    llm,
    prompt_template: str,
    input_state_key: str,
    output_fields: dict,
    memory=None,
):
    """Generic factory for judge/manager nodes.

    Args:
        llm:              LLM instance for this role.
        prompt_template:  Prompt with format placeholders.
        input_state_key:  Sub-state key to read debate history from
                          ('investment_debate_state' or 'risk_debate_state').
        output_fields:    Dict mapping output state keys to how they're populated:
                          {
                              "state_key": "investment_debate_state",  # which sub-state to update
                              "decision_field": "judge_decision",      # field inside sub-state
                              "extra_outputs": {"investment_plan": True},  # top-level state keys
                          }
        memory:           Optional FinancialSituationMemory instance.

    Returns:
        A callable node function for LangGraph.
    """
    def judge_node(state):
        reports = _get_all_reports(state)
        debate_state = state.get(input_state_key, {})
        history = debate_state.get("history", "")

        fmt = {
            **reports,
            "debate_history": history,
            "past_memories": _query_memory(memory, reports),
            "investment_plan": state.get("investment_plan", ""),
            "risk_debate_history": debate_state.get("history", ""),
        }

        prompt = prompt_template.format(**fmt)
        result = llm.invoke([("system", prompt)])
        decision = _extract_content(result)

        # Update sub-state with judge decision
        sk = output_fields["state_key"]
        df = output_fields["decision_field"]
        new_sub_state = {**state.get(sk, {}), df: decision}

        output = {sk: new_sub_state}

        # Add extra top-level outputs
        for key in output_fields.get("extra_outputs", {}):
            output[key] = decision

        return output

    return judge_node
