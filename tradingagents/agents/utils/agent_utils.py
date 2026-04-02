"""Shared utilities for agent nodes."""

from langchain_core.messages import HumanMessage, RemoveMessage


def create_msg_delete():
    """Factory: creates a node that clears messages and injects 'Continue'."""
    def msg_delete_node(state):
        messages = state.get("messages", [])
        delete_messages = [RemoveMessage(id=m.id) for m in messages]
        delete_messages.append(HumanMessage(content="Continue"))
        return {"messages": delete_messages}
    return msg_delete_node


def build_instrument_context(ticker: str) -> str:
    """Build the instrument context string for analyst system prompts."""
    return (
        f"The instrument to analyze is `{ticker}`. "
        f"Use this exact ticker symbol in all tool calls and analysis. "
        f"Do not modify, normalize, or strip any suffix from the ticker."
    )


ANALYST_SYSTEM_WRAPPER = """You are a helpful AI assistant, collaborating with other assistants.
Use the provided tools to progress towards answering the question.
If you are unable to fully answer, that's OK; another assistant with
different tools will help where you left off. Execute what you can
to make progress. If you or any other assistant has the FINAL
TRANSACTION PROPOSAL: **BUY/HOLD/SELL** or deliverable, prefix your
response with FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** so the
team knows to stop. You have access to the following tools: {tool_names}.
{system_message}
For your reference, the current date is {current_date}. {instrument_context}"""
