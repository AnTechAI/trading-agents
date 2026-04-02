"""Default configuration for TradingAgents."""

import os
from pathlib import Path

PROJECT_DIR = str(Path(__file__).parent.resolve())

DEFAULT_CONFIG = {
    # Paths
    "project_dir": PROJECT_DIR,
    "results_dir": os.getenv("TRADINGAGENTS_RESULTS_DIR", "./results"),
    "data_cache_dir": os.path.join(PROJECT_DIR, "dataflows", "data_cache"),

    # LLM Settings (OpenRouter) — one model per role
    # reasoning=True  → complex decision-making (managers, judges)
    # reasoning=False → tool-calling loops, debates, simple tasks
    "llm_roles": {
        "analyst":           {"model": "stepfun/step-3.5-flash:free",                "reasoning": False},
        "researcher":        {"model": "stepfun/step-3.5-flash:free",                "reasoning": False},
        "trader":            {"model": "stepfun/step-3.5-flash:free",                "reasoning": False},
        "risk_debater":      {"model": "stepfun/step-3.5-flash:free",                "reasoning": False},
        "research_manager":  {"model": "nvidia/nemotron-3-super-120b-a12b:free",     "reasoning": True},
        "portfolio_manager": {"model": "nvidia/nemotron-3-super-120b-a12b:free",     "reasoning": True},
        "reflector":         {"model": "stepfun/step-3.5-flash:free",                "reasoning": False},
        "signal_processor":  {"model": "stepfun/step-3.5-flash:free",                "reasoning": False},
    },

    # Debate and Discussion Settings
    "max_debate_rounds": 1,
    "max_risk_discuss_rounds": 1,
    "max_recur_limit": 100,
}
