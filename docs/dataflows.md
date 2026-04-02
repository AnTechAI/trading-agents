# Data Layer (Dataflows)

## Provider: yfinance

All financial data is sourced from **yfinance** (Yahoo Finance). No API keys needed.

## Architecture

```
LangChain @tool functions
    │
    ▼
route_to_vendor(method, *args)   ← interface.py
    │
    ▼
yfinance implementations         ← y_finance.py, yfinance_news.py
    │
    ▼
stockstats (indicator calc)      ← stockstats_utils.py
```

## Available Tools

### Stock Data
| Tool | Function | Description |
|---|---|---|
| `get_stock_data` | `y_finance.get_YFin_data_online()` | OHLCV price data for a date range |

### Technical Indicators
| Tool | Function | Description |
|---|---|---|
| `get_indicators` | `y_finance.get_stock_stats_indicators_window()` | Any stockstats indicator |

Supported indicators:
- Moving Averages: `close_50_sma`, `close_200_sma`, `close_10_ema`
- MACD: `macd`, `macds`, `macdh`
- Momentum: `rsi`
- Bollinger: `boll`, `boll_ub`, `boll_lb`
- Volatility: `atr`
- Volume: `vwma`, `mfi`

### Fundamental Data
| Tool | Function | Description |
|---|---|---|
| `get_fundamentals` | `y_finance.get_fundamentals()` | PE, EPS, margins, growth, debt |
| `get_balance_sheet` | `y_finance.get_balance_sheet()` | Balance sheet (quarterly/annual) |
| `get_cashflow` | `y_finance.get_cashflow()` | Cash flow statement |
| `get_income_statement` | `y_finance.get_income_statement()` | Income statement |

### News
| Tool | Function | Description |
|---|---|---|
| `get_news` | `yfinance_news.get_news_yfinance()` | Company-specific news |
| `get_global_news` | `yfinance_news.get_global_news_yfinance()` | Macro news (Fed, inflation) |
| `get_insider_transactions` | `y_finance.get_insider_transactions()` | Insider trading data |

## Caching

Technical indicator data is cached to CSV files in `dataflows/data_cache/`:
- 15-year bulk download per symbol
- Cached as `{SYMBOL}-YFin-data-{start}-{end}.csv`
- Subsequent requests read from cache

## Retry Logic

All yfinance calls are wrapped with `@yf_retry` decorator:
- 3 retries with exponential backoff (1s, 2s, 3s)
- Handles transient network failures gracefully

## Config

The data cache directory is set in `DEFAULT_CONFIG["data_cache_dir"]`.
The global config is accessible via `dataflows.config.get_config()`.
