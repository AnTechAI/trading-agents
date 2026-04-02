"""Dataflows global configuration module."""

from typing import Dict, Optional
import copy


_config: Optional[Dict] = None


def initialize_config():
    """Initialize config with defaults. Auto-called on module import."""
    global _config
    if _config is None:
        from tradingagents.default_config import DEFAULT_CONFIG
        _config = copy.deepcopy(DEFAULT_CONFIG)


def set_config(config: Dict):
    """Set the global config. Called by TradingAgentsGraph.__init__."""
    global _config
    _config = copy.deepcopy(config)


def get_config() -> Dict:
    """Get a copy of the current config."""
    if _config is None:
        initialize_config()
    return copy.deepcopy(_config)


# Auto-initialize on import
initialize_config()
