# Agent Reference

## Architecture: 3 Factory Patterns

All 11 agents are built using 3 shared factory patterns in `agents/utils/agent_base.py`:

| Pattern | Function | Used By |
|---|---|---|
| **Analyst** | `create_analyst_node()` | 4 Phase I analysts |
| **Debate** | `create_debate_node()` | Bull/Bear researchers, 3 risk debaters |
| **Judge** | `create_judge_node()` | Research Manager, Portfolio Manager |

The **Trader** uses a lightweight custom factory (same helpers, slightly different output shape).

---

## Phase I: Analysts (Tool-Calling)

All analysts share the same loop pattern:
1. Receive state with `company_of_interest` and `trade_date`
2. Build system prompt with `ANALYST_SYSTEM_WRAPPER`
3. Call LLM with tool bindings
4. If LLM requests tools → `ToolNode` executes them → loops back
5. If LLM returns final text → extracted to `{report_key}` → messages cleared

### Market Analyst
- **File**: `agents/analysts/market_analyst.py`
- **Tools**: `get_stock_data`, `get_indicators`
- **Output**: `state["market_report"]`
- **Focus**: OHLCV data, technical indicators, support/resistance

### Social Media Analyst
- **File**: `agents/analysts/social_media_analyst.py`
- **Tools**: `get_news`
- **Output**: `state["sentiment_report"]`
- **Focus**: Social sentiment, trending topics, public perception

### News Analyst
- **File**: `agents/analysts/news_analyst.py`
- **Tools**: `get_news`, `get_global_news`, `get_insider_transactions`
- **Output**: `state["news_report"]`
- **Focus**: Company news, macro trends, insider activity

### Fundamentals Analyst
- **File**: `agents/analysts/fundamentals_analyst.py`
- **Tools**: `get_fundamentals`, `get_balance_sheet`, `get_cashflow`, `get_income_statement`
- **Output**: `state["fundamentals_report"]`
- **Focus**: Financial statements, valuation, profitability

---

## Phase II: Investment Debate

### Bull Researcher
- **File**: `agents/researchers/bull_researcher.py`
- **Role**: Argues FOR investment with evidence from analyst reports
- **Memory**: Uses `bull_memory` for past reflections
- **State**: Writes to `investment_debate_state.bull_history`

### Bear Researcher
- **File**: `agents/researchers/bear_researcher.py`
- **Role**: Argues AGAINST investment with evidence from analyst reports
- **Memory**: Uses `bear_memory` for past reflections
- **State**: Writes to `investment_debate_state.bear_history`

### Research Manager (Judge)
- **File**: `agents/managers/research_manager.py`
- **Role**: Evaluates debate, produces Investment Plan (BUY/HOLD/SELL)
- **LLM Tier**: `research_manager` (reasoning=True)
- **Memory**: Uses `invest_judge_memory`
- **State**: Writes to `investment_plan`

---

## Phase III: Trade Proposal

### Trader
- **File**: `agents/trader/trader.py`
- **Role**: Creates concrete trade proposal with entry/exit targets
- **Memory**: Uses `trader_memory`
- **State**: Writes to `trader_investment_plan`

---

## Phase IV: Risk Debate

All 3 debaters are in a single file: `agents/risk_mgmt/risk_debaters.py`

### Aggressive Debater
- Champions high-reward opportunities, larger positions
- **State**: `risk_debate_state.aggressive_history`

### Conservative Debater
- Protects capital, highlights downside risks
- **State**: `risk_debate_state.conservative_history`

### Neutral Debater
- Balanced view, suggests practical compromises
- **State**: `risk_debate_state.neutral_history`

---

## Phase V: Final Decision

### Portfolio Manager (Judge)
- **File**: `agents/managers/portfolio_manager.py`
- **Role**: Makes FINAL 5-tier decision: BUY / OVERWEIGHT / HOLD / UNDERWEIGHT / SELL
- **LLM Tier**: `portfolio_manager` (reasoning=True)
- **Memory**: Uses `portfolio_manager_memory`
- **State**: Writes to `final_trade_decision`
