"""Graph setup — builds and compiles the LangGraph StateGraph."""

from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from tradingagents.agents.utils.agent_states import AgentState
from tradingagents.agents.utils.agent_utils import create_msg_delete

from tradingagents.agents.analysts.market_analyst import create_market_analyst, MARKET_TOOLS
from tradingagents.agents.analysts.social_media_analyst import create_social_media_analyst, SOCIAL_TOOLS
from tradingagents.agents.analysts.news_analyst import create_news_analyst, NEWS_TOOLS
from tradingagents.agents.analysts.fundamentals_analyst import create_fundamentals_analyst, FUNDAMENTALS_TOOLS

from tradingagents.agents.researchers.bull_researcher import create_bull_researcher
from tradingagents.agents.researchers.bear_researcher import create_bear_researcher
from tradingagents.agents.managers.research_manager import create_research_manager
from tradingagents.agents.managers.portfolio_manager import create_portfolio_manager
from tradingagents.agents.trader.trader import create_trader

from tradingagents.agents.risk_mgmt.risk_debaters import (
    create_aggressive_debater,
    create_conservative_debater,
    create_neutral_debater,
)

from tradingagents.graph.conditional_logic import ConditionalLogic


# Mapping from analyst type to (factory, tools)
ANALYST_REGISTRY = {
    "market": {
        "label": "Market",
        "factory": create_market_analyst,
        "tools": MARKET_TOOLS,
    },
    "social": {
        "label": "Social",
        "factory": create_social_media_analyst,
        "tools": SOCIAL_TOOLS,
    },
    "news": {
        "label": "News",
        "factory": create_news_analyst,
        "tools": NEWS_TOOLS,
    },
    "fundamentals": {
        "label": "Fundamentals",
        "factory": create_fundamentals_analyst,
        "tools": FUNDAMENTALS_TOOLS,
    },
}


class GraphSetup:
    """Builds and compiles the LangGraph StateGraph.

    Wires analyst nodes (with tool loops), debate nodes, and manager nodes
    according to the 5-phase pipeline.
    """

    def __init__(self, config: dict, llm_map: dict,
                 bull_memory=None, bear_memory=None, trader_memory=None,
                 invest_judge_memory=None, portfolio_manager_memory=None):
        """
        Args:
            config:   Merged config dict.
            llm_map:  Dict mapping role name → LLM instance.
                      Expected keys: analyst, researcher, trader,
                      risk_debater, research_manager, portfolio_manager.
        """
        self.config = config
        self.llm_map = llm_map
        self.bull_memory = bull_memory
        self.bear_memory = bear_memory
        self.trader_memory = trader_memory
        self.invest_judge_memory = invest_judge_memory
        self.portfolio_manager_memory = portfolio_manager_memory
        self.conditional_logic = ConditionalLogic(config)

    def setup_graph(self, selected_analysts: list) -> StateGraph:
        """Build and compile the full agent graph.

        Args:
            selected_analysts: List of analyst types to include.

        Returns:
            Compiled LangGraph graph.
        """
        graph = StateGraph(AgentState)

        # --- Register analyst nodes ---
        analyst_order = []
        for analyst_type in selected_analysts:
            if analyst_type not in ANALYST_REGISTRY:
                continue

            reg = ANALYST_REGISTRY[analyst_type]
            label = reg["label"]
            analyst_node = reg["factory"](self.llm_map["analyst"])
            tools = reg["tools"]

            node_name = f"{label} Analyst"
            tools_name = f"tools_{analyst_type}"
            clear_name = f"Msg Clear {label}"

            graph.add_node(node_name, analyst_node)
            graph.add_node(tools_name, ToolNode(tools))
            graph.add_node(clear_name, create_msg_delete())

            analyst_order.append({
                "name": node_name,
                "tools": tools_name,
                "clear": clear_name,
                "type": analyst_type,
            })

        # --- Register debate / manager / trader nodes ---
        graph.add_node("Bull Researcher", create_bull_researcher(self.llm_map["researcher"], self.bull_memory))
        graph.add_node("Bear Researcher", create_bear_researcher(self.llm_map["researcher"], self.bear_memory))
        graph.add_node("Research Manager", create_research_manager(self.llm_map["research_manager"], self.invest_judge_memory))
        graph.add_node("Trader", create_trader(self.llm_map["trader"], self.trader_memory))
        graph.add_node("Aggressive Analyst", create_aggressive_debater(self.llm_map["risk_debater"]))
        graph.add_node("Conservative Analyst", create_conservative_debater(self.llm_map["risk_debater"]))
        graph.add_node("Neutral Analyst", create_neutral_debater(self.llm_map["risk_debater"]))
        graph.add_node("Portfolio Manager", create_portfolio_manager(self.llm_map["portfolio_manager"], self.portfolio_manager_memory))

        # --- Wire edges ---
        # Map analyst types to their conditional logic methods
        analyst_continue_methods = {
            "market": self.conditional_logic.should_continue_market,
            "social": self.conditional_logic.should_continue_social,
            "news": self.conditional_logic.should_continue_news,
            "fundamentals": self.conditional_logic.should_continue_fundamentals,
        }

        # Phase I: Sequential analysts with tool loops
        if analyst_order:
            # START → first analyst
            graph.set_entry_point(analyst_order[0]["name"])

            for i, analyst in enumerate(analyst_order):
                # Analyst → (tool loop | clear)
                continue_fn = analyst_continue_methods[analyst["type"]]
                graph.add_conditional_edges(
                    analyst["name"],
                    continue_fn,
                    {analyst["tools"]: analyst["tools"], analyst["clear"]: analyst["clear"]},
                )

                # Tools → back to analyst
                graph.add_edge(analyst["tools"], analyst["name"])

                # Clear → next analyst or Bull Researcher
                if i < len(analyst_order) - 1:
                    graph.add_edge(analyst["clear"], analyst_order[i + 1]["name"])
                else:
                    graph.add_edge(analyst["clear"], "Bull Researcher")

        # Phase II: Investment debate loop
        graph.add_conditional_edges(
            "Bull Researcher",
            self.conditional_logic.should_continue_debate,
            {
                "Bear Researcher": "Bear Researcher",
                "Research Manager": "Research Manager",
            },
        )
        graph.add_conditional_edges(
            "Bear Researcher",
            self.conditional_logic.should_continue_debate,
            {
                "Bull Researcher": "Bull Researcher",
                "Research Manager": "Research Manager",
            },
        )

        # Phase III: Research Manager → Trader
        graph.add_edge("Research Manager", "Trader")

        # Phase IV: Trader → Risk debate
        graph.add_edge("Trader", "Aggressive Analyst")

        graph.add_conditional_edges(
            "Aggressive Analyst",
            self.conditional_logic.should_continue_risk_analysis,
            {
                "Conservative Analyst": "Conservative Analyst",
                "Portfolio Manager": "Portfolio Manager",
            },
        )
        graph.add_conditional_edges(
            "Conservative Analyst",
            self.conditional_logic.should_continue_risk_analysis,
            {
                "Neutral Analyst": "Neutral Analyst",
                "Portfolio Manager": "Portfolio Manager",
            },
        )
        graph.add_conditional_edges(
            "Neutral Analyst",
            self.conditional_logic.should_continue_risk_analysis,
            {
                "Aggressive Analyst": "Aggressive Analyst",
                "Portfolio Manager": "Portfolio Manager",
            },
        )

        # Phase V: Portfolio Manager → END
        graph.add_edge("Portfolio Manager", END)

        return graph.compile()
