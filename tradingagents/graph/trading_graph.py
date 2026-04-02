"""TradingAgentsGraph — main orchestrator class (public API)."""

import os
import json
import copy
from typing import Tuple, Optional, List

from tradingagents.default_config import DEFAULT_CONFIG
from tradingagents.agents.utils.memory import FinancialSituationMemory
from tradingagents.llm_clients.client import create_llm_client
from tradingagents.dataflows.config import set_config
from tradingagents.graph.setup import GraphSetup
from tradingagents.graph.propagation import Propagator
from tradingagents.graph.reflection import Reflector
from tradingagents.graph.signal_processing import SignalProcessor


class TradingAgentsGraph:
    """Top-level orchestrator for the TradingAgents system.

    Composes graph setup, propagation, reflection, and signal processing.
    Creates one LLM per role from config["llm_roles"].

    Example:
        >>> ta = TradingAgentsGraph(
        ...     selected_analysts=["market", "news", "fundamentals"],
        ... )
        >>> final_state, decision = ta.propagate("NVDA", "2024-05-10")
        >>> print(decision)  # "BUY"
    """

    def __init__(
        self,
        selected_analysts: Optional[List[str]] = None,
        debug: bool = False,
        config: Optional[dict] = None,
        callbacks: Optional[list] = None,
    ):
        """Initialize the TradingAgents system.

        Args:
            selected_analysts: List of analyst types. Default: all 4.
            debug: Enable streaming debug output.
            config: Configuration overrides (merged with DEFAULT_CONFIG).
            callbacks: LangChain callback handlers (e.g., SSECallbackHandler).
        """
        self.selected_analysts = selected_analysts or ["market", "social", "news", "fundamentals"]
        self.debug = debug
        self.callbacks = callbacks or []

        # Merge config
        self.config = copy.deepcopy(DEFAULT_CONFIG)
        if config:
            self.config.update(config)

        # Set global dataflows config
        set_config(self.config)

        # Create per-role LLMs from config["llm_roles"]
        self.llm_map = self._build_llm_map()

        # Create memory instances
        self.bull_memory = FinancialSituationMemory("bull_memory", self.config)
        self.bear_memory = FinancialSituationMemory("bear_memory", self.config)
        self.trader_memory = FinancialSituationMemory("trader_memory", self.config)
        self.invest_judge_memory = FinancialSituationMemory("invest_judge_memory", self.config)
        self.portfolio_manager_memory = FinancialSituationMemory("portfolio_manager_memory", self.config)

        # Build graph
        graph_setup = GraphSetup(
            config=self.config,
            llm_map=self.llm_map,
            bull_memory=self.bull_memory,
            bear_memory=self.bear_memory,
            trader_memory=self.trader_memory,
            invest_judge_memory=self.invest_judge_memory,
            portfolio_manager_memory=self.portfolio_manager_memory,
        )
        self.graph = graph_setup.setup_graph(self.selected_analysts)

        # Reflector & signal processor use their own role LLMs
        self.reflector = Reflector(self.llm_map["reflector"])
        self.signal_processor = SignalProcessor(self.llm_map["signal_processor"])

        # Store last state for reflection
        self._last_state = None

    def _build_llm_map(self) -> dict:
        """Create one LLM instance per role from config['llm_roles'].

        Returns:
            Dict mapping role name → LLM instance.
        """
        llm_roles = self.config.get("llm_roles", {})
        llm_map = {}

        for role, settings in llm_roles.items():
            llm_map[role] = create_llm_client(
                model=settings["model"],
                reasoning=settings.get("reasoning", False),
                callbacks=self.callbacks,
            )

        return llm_map

    def propagate(self, company_name: str, trade_date: str) -> Tuple[dict, str]:
        """Run the full analysis pipeline.

        Args:
            company_name: Ticker symbol (e.g., 'NVDA').
            trade_date: Trading date (e.g., '2024-05-10').

        Returns:
            Tuple of (final_state, extracted_rating).
        """
        init_state = Propagator.create_initial_state(company_name, trade_date)
        recursion_limit = self.config.get("max_recur_limit", 100)

        if self.debug:
            final_state = None
            for chunk in self.graph.stream(
                init_state,
                stream_mode="values",
                config={"recursion_limit": recursion_limit},
            ):
                final_state = chunk
                if "messages" in chunk and chunk["messages"]:
                    chunk["messages"][-1].pretty_print()
        else:
            final_state = self.graph.invoke(
                init_state,
                config={"recursion_limit": recursion_limit},
            )

        self._last_state = final_state

        # Extract rating
        full_signal = final_state.get("final_trade_decision", "")
        rating = self.process_signal(full_signal)

        # Log state
        self._save_state_log(company_name, trade_date, final_state)

        return final_state, rating

    def process_signal(self, full_signal: str) -> str:
        """Extract BUY/OVERWEIGHT/HOLD/UNDERWEIGHT/SELL from text."""
        return self.signal_processor.process_signal(full_signal)

    def reflect_and_remember(self, returns_losses: float):
        """Post-trade reflection updating all 5 memory instances.

        Call after obtaining actual returns from a trade.

        Args:
            returns_losses: Actual profit/loss (positive = gain, negative = loss).
        """
        if self._last_state is None:
            raise ValueError("No state available for reflection. Run propagate() first.")

        self.reflector.reflect_bull_researcher(self._last_state, returns_losses, self.bull_memory)
        self.reflector.reflect_bear_researcher(self._last_state, returns_losses, self.bear_memory)
        self.reflector.reflect_trader(self._last_state, returns_losses, self.trader_memory)
        self.reflector.reflect_invest_judge(self._last_state, returns_losses, self.invest_judge_memory)
        self.reflector.reflect_portfolio_manager(self._last_state, returns_losses, self.portfolio_manager_memory)

    def get_all_memories(self) -> dict:
        """Get all memory data for serialization."""
        return {
            "bull_memory": self.bull_memory.get_all_data(),
            "bear_memory": self.bear_memory.get_all_data(),
            "trader_memory": self.trader_memory.get_all_data(),
            "invest_judge_memory": self.invest_judge_memory.get_all_data(),
            "portfolio_manager_memory": self.portfolio_manager_memory.get_all_data(),
        }

    def _save_state_log(self, ticker: str, trade_date: str, state: dict):
        """Save the full state to a JSON log file."""
        results_dir = self.config.get("results_dir", "./results")
        log_dir = os.path.join(results_dir, ticker, "TradingAgentsStrategy_logs")
        os.makedirs(log_dir, exist_ok=True)

        log_file = os.path.join(log_dir, f"full_states_log_{trade_date}.json")

        log_data = {
            "ticker": ticker,
            "trade_date": trade_date,
            "market_report": state.get("market_report", ""),
            "sentiment_report": state.get("sentiment_report", ""),
            "news_report": state.get("news_report", ""),
            "fundamentals_report": state.get("fundamentals_report", ""),
            "investment_debate_state": state.get("investment_debate_state", {}),
            "investment_plan": state.get("investment_plan", ""),
            "trader_investment_plan": state.get("trader_investment_plan", ""),
            "risk_debate_state": state.get("risk_debate_state", {}),
            "final_trade_decision": state.get("final_trade_decision", ""),
        }

        try:
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(log_data, f, indent=2, default=str)
        except Exception:
            pass  # Non-critical: don't crash if log writing fails
