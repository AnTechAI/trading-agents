# TradingAgents — System Architecture

## Overview

TradingAgents is a multi-agent LLM framework for stock analysis and trading decisions.
It uses **LangGraph** to orchestrate a pipeline of specialized AI agents that gather data,
debate investment merits, assess risk, and produce a final trade recommendation.

All LLM calls go through **OpenRouter** (`langchain_openai.ChatOpenAI` pointed at `https://openrouter.ai/api/v1`).

## 5-Phase Pipeline

```
┌─────────────────────────────────────────────────────────────────────┐
│                        PHASE I: DATA GATHERING                      │
│  Market Analyst → Social Analyst → News Analyst → Fundamentals      │
│  (each runs a tool-calling loop, then clears messages)              │
└─────────────────────────┬───────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     PHASE II: INVESTMENT DEBATE                     │
│  Bull Researcher ↔ Bear Researcher  (N rounds)                      │
│  → Research Manager (judge) produces Investment Plan                │
└─────────────────────────┬───────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      PHASE III: TRADE PROPOSAL                      │
│  Trader creates concrete trade plan from Investment Plan            │
└─────────────────────────┬───────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       PHASE IV: RISK DEBATE                         │
│  Aggressive ↔ Conservative ↔ Neutral  (N rounds, 3-way rotation)   │
└─────────────────────────┬───────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      PHASE V: FINAL DECISION                        │
│  Portfolio Manager → 5-tier rating: BUY/OVERWEIGHT/HOLD/UNDER/SELL │
└─────────────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
tradingagents/
├── __init__.py              # Package root
├── default_config.py        # DEFAULT_CONFIG with llm_roles, paths, debate settings
│
├── llm_clients/
│   ├── __init__.py
│   └── client.py            # create_llm_client() → NormalizedChatOpenAI via OpenRouter
│
├── agents/
│   ├── analysts/            # Phase I: 4 tool-calling analysts
│   │   ├── market_analyst.py
│   │   ├── social_media_analyst.py
│   │   ├── news_analyst.py
│   │   └── fundamentals_analyst.py
│   │
│   ├── researchers/         # Phase II: bull/bear debate participants
│   │   ├── bull_researcher.py
│   │   └── bear_researcher.py
│   │
│   ├── managers/            # Phase II judge + Phase V final decision
│   │   ├── research_manager.py
│   │   └── portfolio_manager.py
│   │
│   ├── trader/              # Phase III: trade proposal
│   │   └── trader.py
│   │
│   ├── risk_mgmt/           # Phase IV: 3-way risk debate (single file)
│   │   └── risk_debaters.py
│   │
│   └── utils/
│       ├── agent_base.py    # 3 shared factory patterns (analyst, debate, judge)
│       ├── agent_states.py  # AgentState, InvestDebateState, RiskDebateState
│       ├── agent_utils.py   # ANALYST_SYSTEM_WRAPPER, build_instrument_context
│       ├── memory.py        # FinancialSituationMemory (BM25-based)
│       ├── core_stock_tools.py
│       ├── technical_indicators_tools.py
│       ├── fundamental_data_tools.py
│       └── news_data_tools.py
│
├── dataflows/
│   ├── config.py            # Global config get/set
│   ├── interface.py         # route_to_vendor() dispatcher
│   ├── y_finance.py         # yfinance OHLCV, fundamentals, insider data
│   ├── yfinance_news.py     # yfinance news retrieval
│   └── stockstats_utils.py  # Technical indicator calculation + caching
│
└── graph/
    ├── __init__.py
    ├── trading_graph.py     # TradingAgentsGraph — public API, builds per-role LLMs
    ├── setup.py             # GraphSetup — wires LangGraph StateGraph
    ├── conditional_logic.py # Edge routing (tool loops, debate termination)
    ├── propagation.py       # Initial state creation
    ├── reflection.py        # Post-trade reflection → memory updates
    └── signal_processing.py # Extract BUY/SELL/HOLD rating from text
```

## Key Classes

| Class | File | Purpose |
|---|---|---|
| `TradingAgentsGraph` | `graph/trading_graph.py` | Public API. Builds LLMs, memory, graph; runs `propagate()` |
| `GraphSetup` | `graph/setup.py` | Wires the StateGraph nodes and edges |
| `NormalizedChatOpenAI` | `llm_clients/client.py` | ChatOpenAI subclass that normalizes list-of-blocks content |
| `FinancialSituationMemory` | `agents/utils/memory.py` | BM25 lexical retrieval of past reflections |
| `ConditionalLogic` | `graph/conditional_logic.py` | Routing decisions for tool loops and debate termination |
| `Reflector` | `graph/reflection.py` | Post-trade analysis → memory storage |
| `SignalProcessor` | `graph/signal_processing.py` | Extract rating word from LLM text |

## Agent State Flow

The `AgentState` (extends LangGraph `MessagesState`) carries:

- `company_of_interest`, `trade_date` — inputs
- `market_report`, `sentiment_report`, `news_report`, `fundamentals_report` — Phase I outputs
- `investment_debate_state` — Phase II bull/bear debate tracking
- `investment_plan` — Phase II output (Research Manager's decision)
- `trader_investment_plan` — Phase III output
- `risk_debate_state` — Phase IV 3-way debate tracking
- `final_trade_decision` — Phase V output (Portfolio Manager's decision)
