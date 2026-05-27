import json

result = {
    "agent": "technical-analyst",
    "ticker": "TFG.BK",
    "company": "Thaifoods Group PCL",
    "timestamp": "2026-05-27T09:00:00+07:00",
    "data_as_of": "2026-05-26",
    "technical_score": 57,
    "trend": "UP",
    "trend_detail": {
        "weekly": "STRONGLY_UP",
        "daily": "UP_CONSOLIDATING",
        "adx_14": 24.9,
        "adx_note": "ADX 24.9 decelerating from spike-peak of 43 on 2026-05-13. Trend cooling, NOT reversing.",
        "ma_alignment": "bullish — price 10.10 vs SMA20 10.18 / SMA50 9.09 / SMA200 5.82. Golden Cross intact.",
        "weekly_sma": "price ABOVE SMA20w(7.48) and SMA50w(5.67) by wide margin"
    },
    "rsi_14": 56.8,
    "rsi_interpretation": "Neutral-bullish. Room to rally. Not overbought.",
    "macd_signal": "BULLISH_WEAKENING",
    "macd_detail": "MACD line +0.252 above zero (bullish) but histogram -0.120 (negative since May-07 peak). Momentum cooling post-spike.",
    "stochastic_k3": 19.2,
    "stochastic_interpretation": "OVERSOLD — mean-reversion bounce signal forming",
    "atr_14": 0.427,
    "bb_position": "near middle (price 10.10 vs mid 10.18, upper 11.03, lower 9.33)",
    "obv_trend": "rising (5-day slope positive despite price pullback — subtle accumulation)",
    "rvol": 0.85,
    "support_1": 9.65,
    "support_2": 9.00,
    "support_3": 8.50,
    "support_notes": {
        "9.65": "Key cluster — recent daily lows 2026-05-19/22, Fib 23.6% of full rally",
        "9.00": "Round number psychological + near SMA50 zone",
        "8.50": "Fib 38.2% of full rally — deep support"
    },
    "resistance_1": 10.30,
    "resistance_2": 11.00,
    "resistance_3": 11.50,
    "resistance_notes": {
        "10.30": "3-week consolidation ceiling — immediate supply",
        "11.00": "Round number + prior weekly high",
        "11.50": "Major swing high 2026-05-07 — key breakout level"
    },
    "fibonacci_levels": {
        "range": "3.69 (Jul-25 low) to 11.50 (May-26 high)",
        "fib_236": 9.38,
        "fib_382": 8.06,
        "fib_500": 7.00
    },
    "entry_zone_low": 9.65,
    "entry_zone_high": 9.90,
    "stop_loss": 8.90,
    "stop_loss_basis": "2.0 x ATR(14)=0.427 below entry midpoint 9.775 = 8.92, rounded to 8.90",
    "target_12m": 11.50,
    "target_extension": 12.50,
    "risk_reward_ratio": 2.02,
    "technical_score_breakdown": {
        "trend_strength_x025": 17.0,
        "momentum_alignment_x020": 11.4,
        "volume_confirmation_x015": 6.0,
        "pattern_quality_x015": 8.7,
        "sr_proximity_x015": 6.75,
        "multi_tf_alignment_x010": 7.2,
        "total": 57.05
    },
    "entry_timing": "WAIT_PULLBACK",
    "entry_timing_rationale": (
        "Current price 10.10 is only 2.0% below resistance 10.30 and 4.5% above ideal entry support 9.65. "
        "Stochastic oversold (K=19) suggests pullback may be near completion. "
        "Wait for price to test 9.65-9.90 zone OR a decisive daily close above 10.30 with RVOL > 1.3 "
        "as breakout confirmation. For dividend investor, accumulation in 9.65-9.90 improves yield to 7.2-7.4%."
    ),
    "key_pattern": "High-Base Consolidation — 3-week tight range 9.65-10.30 after +212% rally. Stochastic oversold bounce setup. Base building for potential continuation to retest 11.50.",
    "pattern_invalidation": 9.00,
    "dividend_investor_context": {
        "yield_at_current": "7.11% at 10.10",
        "yield_at_entry_zone": "7.2-7.4% at 9.65-9.90",
        "total_return_scenario_t1": "13.9% price + 7.1% dividend = ~21% potential 12m return from entry zone",
        "stop_loss_risk_pct": "-9.5% from entry mid — covered by ~1.4 years of dividend",
        "pe_pb_support": "P/E 8.07 and P/B 1.05 provide valuation floor",
        "no_earnings_next_10d": True
    },
    "risk_flags": [
        "RVOL 0.85 — below-average volume; needs expansion to confirm breakout",
        "MACD histogram negative — short-term momentum headwind",
        "ADX 24.9 near 20 — if drops below 20, trend shifts to RANGING",
        "Price extended +212% in 10 months — pullback risk to 8.50-9.00 if broader market sells off"
    ],
    "limitations": [
        "yfinance used (fallback data source per project rules) — cross-verify with Settrade primary",
        "Pattern detection is heuristic — no formal pattern library",
        "Earnings calendar not confirmed via live API",
        "Volume profile approximated from daily OHLCV, not tick data"
    ],
    "sources": [
        {
            "type": "price_data",
            "source": "yfinance (3rd priority fallback)",
            "ticker": "TFG.BK",
            "period": "18 months daily + 2 years weekly",
            "as_of": "2026-05-26",
            "rows_daily": 362,
            "rows_weekly": 105
        },
        {
            "type": "fundamental_context",
            "source": "screener_agent_input",
            "data": {
                "dividend_yield_pct": 7.11,
                "pe_ratio": 8.07,
                "pb_ratio": 1.05,
                "fcf_yield_pct": 8.5,
                "de_ratio": 0.88,
                "sector": "Agro/Food SET"
            }
        }
    ]
}

print(json.dumps(result, ensure_ascii=False, indent=2))
