# LLM Configuration Guide

## Provider: OpenRouter

All LLM calls route through **OpenRouter** (`https://openrouter.ai/api/v1`), which provides
access to 200+ models from OpenAI, Anthropic, Google, Meta, etc. via a single API key.

### Environment Variable

```
OPENROUTER_API_KEY=sk-or-v1-...
```

Set this in `.env` or export it in your shell.

## Per-Role Model Mapping

Each agent role gets its own model. Configured in `default_config.py` → `llm_roles`:

```python
"llm_roles": {
    "analyst":           {"model": "stepfun/step-3.5-flash:free",            "reasoning": False},
    "researcher":        {"model": "stepfun/step-3.5-flash:free",            "reasoning": False},
    "trader":            {"model": "stepfun/step-3.5-flash:free",            "reasoning": False},
    "risk_debater":      {"model": "stepfun/step-3.5-flash:free",            "reasoning": False},
    "research_manager":  {"model": "nvidia/nemotron-3-super-120b-a12b:free", "reasoning": True},
    "portfolio_manager": {"model": "nvidia/nemotron-3-super-120b-a12b:free", "reasoning": True},
    "reflector":         {"model": "stepfun/step-3.5-flash:free",            "reasoning": False},
    "signal_processor":  {"model": "stepfun/step-3.5-flash:free",            "reasoning": False},
}
```

### Role → Agent Mapping

| Role Key | Used By | Reasoning? |
|---|---|---|
| `analyst` | Market, Social, News, Fundamentals analysts | No — tool-calling loops |
| `researcher` | Bull Researcher, Bear Researcher | No — debate arguments |
| `trader` | Trader | No — trade proposal |
| `risk_debater` | Aggressive, Conservative, Neutral debaters | No — risk debate |
| `research_manager` | Research Manager (investment judge) | **Yes** — complex decision |
| `portfolio_manager` | Portfolio Manager (final decision) | **Yes** — complex decision |
| `reflector` | Post-trade reflection system | No — reflection generation |
| `signal_processor` | Signal extraction (BUY/SELL/HOLD) | No — simple extraction |

## Reasoning Mode

When `reasoning=True`, the LLM is called with OpenRouter's reasoning flag:

```python
extra_body={"extra_body": {"reasoning": {"enabled": True}}}
```

This enables chain-of-thought reasoning for models that support it.
The `NormalizedChatOpenAI` class automatically strips reasoning/thinking blocks
from the response, returning only the final text content.

## Overriding Models at Runtime

Pass config overrides when constructing `TradingAgentsGraph`:

```python
ta = TradingAgentsGraph(config={
    "llm_roles": {
        "analyst":           {"model": "google/gemini-2.0-flash-001", "reasoning": False},
        "research_manager":  {"model": "anthropic/claude-sonnet-4", "reasoning": True},
        # ... other roles keep defaults
    }
})
```

## LLM Client Internals

`create_llm_client()` in `llm_clients/client.py`:

1. Resolves API key from argument or `OPENROUTER_API_KEY` env var
2. Points `ChatOpenAI` at `https://openrouter.ai/api/v1`
3. Optionally enables reasoning via `extra_body`
4. Returns `NormalizedChatOpenAI` — a subclass that normalizes `response.content`
   from list-of-blocks format to plain string
