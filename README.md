# TradingAgents

A multi-agent LLM financial trading framework powered by LangGraph and OpenRouter. Eleven specialized AI agents collaborate across a 5-phase pipeline to produce a final investment rating for any publicly traded stock.

---

## Overview

TradingAgents simulates a professional investment firm's research and risk management process. Four analysts gather data, two researchers debate the investment thesis, a research manager arbitrates, a trader drafts a concrete proposal, three risk analysts debate position sizing, and a portfolio manager delivers the final verdict.

```
Phase I   → 4 Analysts (Market, Social, News, Fundamentals)
Phase II  → Bull vs. Bear Investment Debate
Phase III → Research Manager + Trader
Phase IV  → 3-Way Risk Debate (Aggressive, Conservative, Neutral)
Phase V   → Portfolio Manager Final Decision
```

**Output ratings:** `BUY` · `OVERWEIGHT` · `HOLD` · `UNDERWEIGHT` · `SELL`

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set your API key

TradingAgents uses [OpenRouter](https://openrouter.ai) for LLM access (200+ models supported).

```bash
export OPENROUTER_API_KEY="your-key-here"
```

### 3. Run an analysis

```python
from tradingagents.graph import TradingAgentsGraph

ta = TradingAgentsGraph(
    selected_analysts=["market", "news", "fundamentals"],
    debug=True,
)

final_state, decision = ta.propagate("NVDA", "2024-05-10")
print(decision)  # e.g. "BUY"
```

---

## Project Structure

```
tradingagents/
├── agents/
│   ├── analysts/          # Phase I: data-gathering agents
│   │   ├── market_analyst.py
│   │   ├── social_media_analyst.py
│   │   ├── news_analyst.py
│   │   └── fundamentals_analyst.py
│   ├── researchers/       # Phase II: investment debate
│   │   ├── bull_researcher.py
│   │   └── bear_researcher.py
│   ├── managers/          # Phase III & V: judges
│   │   ├── research_manager.py
│   │   └── portfolio_manager.py
│   ├── trader/            # Phase III: trade proposal
│   │   └── trader.py
│   ├── risk_mgmt/         # Phase IV: risk debate
│   │   └── risk_debaters.py
│   └── utils/
│       ├── agent_base.py         # Shared node factory functions
│       ├── agent_states.py       # LangGraph state definitions
│       ├── agent_utils.py        # Prompt wrappers, message utilities
│       ├── memory.py             # BM25-based situation memory
│       ├── core_stock_tools.py
│       ├── technical_indicators_tools.py
│       ├── fundamental_data_tools.py
│       └── news_data_tools.py
├── dataflows/
│   ├── interface.py       # Vendor routing layer
│   ├── y_finance.py       # yfinance OHLCV + fundamentals
│   ├── yfinance_news.py   # Company and macro news
│   ├── stockstats_utils.py
│   └── config.py
├── graph/
│   ├── trading_graph.py   # Main orchestrator (public API)
│   ├── setup.py           # LangGraph StateGraph builder
│   ├── conditional_logic.py
│   ├── propagation.py
│   ├── reflection.py
│   └── signal_processing.py
├── llm_clients/
│   └── client.py          # OpenRouter LLM factory
└── default_config.py      # Model assignments and settings
```

---

## Configuration

All settings live in `tradingagents/default_config.py`. You can override any key by passing a `config` dict to `TradingAgentsGraph`.

```python
ta = TradingAgentsGraph(
    config={
        "max_debate_rounds": 2,
        "max_risk_discuss_rounds": 2,
        "llm_roles": {
            "analyst":           {"model": "stepfun/step-3.5-flash:free",            "reasoning": False},
            "researcher":        {"model": "stepfun/step-3.5-flash:free",            "reasoning": False},
            "trader":            {"model": "stepfun/step-3.5-flash:free",            "reasoning": False},
            "risk_debater":      {"model": "stepfun/step-3.5-flash:free",            "reasoning": False},
            "research_manager":  {"model": "nvidia/nemotron-3-super-120b-a12b:free", "reasoning": True},
            "portfolio_manager": {"model": "nvidia/nemotron-3-super-120b-a12b:free", "reasoning": True},
            "reflector":         {"model": "stepfun/step-3.5-flash:free",            "reasoning": False},
            "signal_processor":  {"model": "stepfun/step-3.5-flash:free",            "reasoning": False},
        },
    }
)
```

### Key configuration options

| Key | Default | Description |
|-----|---------|-------------|
| `max_debate_rounds` | `1` | Bull/bear debate turns per side |
| `max_risk_discuss_rounds` | `1` | Risk debate turns per analyst |
| `max_recur_limit` | `100` | LangGraph recursion limit |
| `results_dir` | `./results` | Directory for JSON state logs |
| `data_cache_dir` | `tradingagents/dataflows/data_cache` | yfinance bulk data cache |

---

## Selecting Analysts

Pass any subset of the four available analyst types. Fewer analysts means faster runs and lower API costs.

```python
# All four analysts (default)
ta = TradingAgentsGraph(selected_analysts=["market", "social", "news", "fundamentals"])

# Minimal — just price + fundamentals
ta = TradingAgentsGraph(selected_analysts=["market", "fundamentals"])
```

| Analyst | Data fetched |
|---------|-------------|
| `market` | OHLCV prices, technical indicators (SMA, EMA, MACD, RSI, Bollinger Bands, ATR) |
| `social` | Recent news used as social sentiment signal |
| `news` | Company-specific news + global macro news + insider transactions |
| `fundamentals` | P/E, EPS, margins, balance sheet, cash flow, income statement |

---

## Memory and Reflection

After a trade's actual return is known, call `reflect_and_remember` to update all five agent memories. Future analyses on similar market situations will benefit from these lessons.

```python
# Run analysis
final_state, decision = ta.propagate("NVDA", "2024-05-10")

# ... time passes, trade closes ...

# Store reflection (positive = profit, negative = loss)
ta.reflect_and_remember(returns_losses=0.12)
```

Memory is stored in-process using BM25 lexical similarity. No embeddings or external vector databases are required. To persist memory across sessions, serialize with:

```python
all_memories = ta.get_all_memories()
# Save to disk as JSON, reload and re-add on next run
```

---

## Output

`propagate()` returns a tuple of `(final_state, rating)`.

- `final_state` — the full LangGraph `AgentState` dict including all reports, debate transcripts, and decisions
- `rating` — one of `BUY`, `OVERWEIGHT`, `HOLD`, `UNDERWEIGHT`, `SELL`

A JSON log of the full state is also written to:
```
results/<TICKER>/TradingAgentsStrategy_logs/full_states_log_<DATE>.json
```

### Accessing intermediate outputs

```python
state, rating = ta.propagate("AAPL", "2024-06-01")

print(state["market_report"])
print(state["fundamentals_report"])
print(state["investment_debate_state"]["history"])   # full bull/bear transcript
print(state["investment_plan"])                      # research manager decision
print(state["trader_investment_plan"])               # concrete trade proposal
print(state["risk_debate_state"]["history"])         # risk debate transcript
print(state["final_trade_decision"])                 # portfolio manager full text
print(rating)                                        # extracted single word
```

---

## Streaming / Debug Mode

Set `debug=True` to stream agent messages to stdout as they are produced.

```python
ta = TradingAgentsGraph(debug=True)
ta.propagate("TSLA", "2024-03-15")
```

You can also pass LangChain callback handlers for custom logging or SSE streaming:

```python
from langchain_core.callbacks import BaseCallbackHandler

ta = TradingAgentsGraph(callbacks=[MyCallbackHandler()])
```

---

## Data Sources

All market data is fetched via [yfinance](https://github.com/ranaroussi/yfinance) at runtime. No paid data subscriptions are required.

Technical indicators are calculated with [stockstats](https://github.com/jealous/stockstats). Bulk historical data is cached locally in `data_cache_dir` to avoid redundant downloads.

---

## Architecture Notes

- **Agent base factories** (`agent_base.py`) — three patterns cover all 11 agents: `create_analyst_node` (tool-calling loop), `create_debate_node` (debate participant), `create_judge_node` (manager/judge).
- **Vendor routing** (`dataflows/interface.py`) — all tool calls go through a single routing layer, making it straightforward to swap yfinance for another data provider.
- **One LLM per role** — each of the 8 roles gets its own LLM instance configured independently in `llm_roles`. Use `reasoning=True` for manager/judge roles that benefit from chain-of-thought.
- **Debate termination** — `ConditionalLogic` counts debate rounds via state counters and routes to the manager node once `count >= N × max_rounds`.

---

## Requirements

- Python 3.10+
- `OPENROUTER_API_KEY` environment variable

Key dependencies: `langgraph`, `langchain-openai`, `yfinance`, `stockstats`, `rank-bm25`

---

## License

See `LICENSE` for details.
