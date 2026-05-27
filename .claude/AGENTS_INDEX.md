# Agents Index
> Quick-reference for orchestrator routing. Full prompts in `.claude/agents/`.
> Format: name | model | role | primary_output_field

## Dispatch Order for /analyze
```
[PARALLEL]  fundamental  technical  news-sentiment  macro-economic
[SEQUENTIAL] bull-researcher + bear-researcher (3 rounds, needs all 4 above)
[GATE]       risk-manager  (needs debate output)
[FINAL]      report-writer (needs risk-manager approval)
```

## Agent Registry

| Agent | Model | Trigger / Role | Key Output |
|---|---|---|---|
| orchestrator | opus | All workflows — parse intent, dispatch, synthesize | `action`, `final_score`, `conviction` |
| fundamental-analyst | opus | Intrinsic value, filings (10-K/56-1), red flags | `fundamental_score`, `intrinsic_value`, `key_ratios` |
| technical-analyst | haiku | 30+ indicators, patterns, S/R levels, entry/stop | `technical_score`, `signal.entry_zone`, `signal.stop_loss` |
| news-sentiment | haiku | 48h news + social, event detection | `sentiment_score`, `events_detected`, `top_headlines` |
| macro-economic | haiku | Regime classification, sector rotation, THB/rates | `regime`, `macro_alignment_for_ticker`, `recommended_tilts` |
| screener | haiku | Universe filter → ranked tickers (≤25) | `results[]`, `passed_filter` |
| bull-researcher | opus | Strongest BUY thesis from analyst data (3 rounds) | `arguments[]`, `bull_case_scenario` |
| bear-researcher | opus | Strongest AGAINST thesis, surfaces hidden risks (3 rounds) | `arguments[]`, `bear_case_scenario`, `leading_indicators` |
| risk-manager | opus | VETO gate: position sizing, limits, stop validation | `decision`, `approved_proposal`, `validation_results` |
| portfolio-monitor | haiku | P&L, drawdown, alerts, sector concentration | `alerts[]`, `portfolio_summary`, `recommended_actions` |
| report-writer | haiku | Thai markdown + LINE/Telegram + decisions.jsonl log | `report_path`, `line_message` |

## Score Formula (→ CLAUDE.md §3)
```
value_score    = fundamental(×0.7) + macro_alignment(×0.3)
momentum_score = technical(×0.6)   + sentiment(×0.4)
final_score    = value_score(×0.6) + momentum_score(×0.4)

STRONG_BUY ≥75 | BUY ≥60 | HOLD ≥40 | REDUCE ≥25 | SELL <25
```

## Parallel-Safe Agents (can run simultaneously)
fundamental-analyst, technical-analyst, news-sentiment, macro-economic, screener, portfolio-monitor

## Sequential-Only
bull-researcher, bear-researcher → wait for 4 analysts
risk-manager → wait for debate complete
report-writer → wait for risk-manager
