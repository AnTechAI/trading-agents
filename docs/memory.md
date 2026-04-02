# Memory System

## Overview

TradingAgents uses **BM25 lexical retrieval** for agent memory. No embeddings, no API calls — works fully offline.

Each agent role that participates in decision-making has its own `FinancialSituationMemory` instance.

## Architecture

```
Post-trade reflection
    │
    ▼
Reflector.reflect_*()         ← reflection.py
    │  generates reflection text via LLM
    ▼
memory.add_situations([        ← memory.py
    (market_situation, reflection)
])
    │  stores and rebuilds BM25 index
    ▼
Future runs:
memory.get_memories(current_situation, n_matches=2)
    │  BM25 similarity search
    ▼
Agent prompt includes past reflections
```

## 5 Memory Instances

| Instance | Used By | Stores |
|---|---|---|
| `bull_memory` | Bull Researcher | Bull argument reflections |
| `bear_memory` | Bear Researcher | Bear argument reflections |
| `trader_memory` | Trader | Trade proposal reflections |
| `invest_judge_memory` | Research Manager | Investment decision reflections |
| `portfolio_manager_memory` | Portfolio Manager | Final decision reflections |

## How It Works

### Storage
```python
memory.add_situations([
    (situation_description, reflection_text)
])
```
- `situation_description`: Concatenation of all 4 analyst reports
- `reflection_text`: LLM-generated analysis of what went right/wrong

### Retrieval
```python
matches = memory.get_memories(current_situation, n_matches=2)
# Returns: [{"matched_situation": ..., "recommendation": ..., "similarity_score": ...}]
```
- Tokenizes text with simple whitespace + punctuation splitting
- Uses BM25Okapi scoring to find most similar past situations
- Returns top-N matches with normalized similarity scores

## Reflection Prompt

The `Reflector` uses a structured 4-step analysis framework:
1. **Reasoning**: Was the decision correct? What factors contributed?
2. **Improvement**: Specific revisions and corrective actions
3. **Summary**: Lessons learned
4. **Query**: Condensed insights (≤ 1000 tokens) for future reference

## Usage

```python
# After a trade with known returns:
ta.reflect_and_remember(returns_losses=0.05)  # 5% gain

# Serialize memories for persistence:
all_memories = ta.get_all_memories()
```

## Implementation Notes

- **No persistence by default**: Memories live in-memory. Use `get_all_memories()` to serialize.
- **BM25Okapi**: Probabilistic relevance model. Good for financial text matching.
- **Index rebuilt** on every `add_situations()` call (fast for typical usage sizes).
