"""
SCB.BK Technical Analysis Script
Date: 2026-05-27
Agent: technical-analyst
"""

import yfinance as yf
import pandas as pd
import numpy as np
import json
import warnings
warnings.filterwarnings('ignore')

TICKER = 'SCB.BK'
ANALYSIS_DATE = '2026-05-27'

# -----------------------------------------------
# 1. Fetch Data
# -----------------------------------------------
df = yf.download(TICKER, period='2y', interval='1d', auto_adjust=True, progress=False)
if hasattr(df.columns, 'levels'):
    df.columns = df.columns.droplevel(1)
df = df.dropna()
df = df.sort_index()

print(f"Data fetched: {df.shape[0]} rows, {df.index[0].date()} to {df.index[-1].date()}")
print(df.tail(5).to_string())

close = df['Close']
high  = df['High']
low   = df['Low']
vol   = df['Volume']
n     = len(df)

# -----------------------------------------------
# 2. Moving Averages
# -----------------------------------------------
def sma(s, w): return s.rolling(w).mean()
def ema(s, w): return s.ewm(span=w, adjust=False).mean()

sma20  = sma(close, 20)
sma50  = sma(close, 50)
sma200 = sma(close, 200)
ema12  = ema(close, 12)
ema26  = ema(close, 26)

# -----------------------------------------------
# 3. MACD
# -----------------------------------------------
macd_line   = ema12 - ema26
signal_line = ema(macd_line, 9)
macd_hist   = macd_line - signal_line

# -----------------------------------------------
# 4. RSI
# -----------------------------------------------
def calc_rsi(s, period=14):
    delta = s.diff()
    gain  = delta.clip(lower=0).rolling(period).mean()
    loss  = (-delta.clip(upper=0)).rolling(period).mean()
    rs    = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))

rsi14 = calc_rsi(close, 14)

# -----------------------------------------------
# 5. Bollinger Bands
# -----------------------------------------------
bb_mid   = sma20
bb_std   = close.rolling(20).std()
bb_upper = bb_mid + 2 * bb_std
bb_lower = bb_mid - 2 * bb_std
bb_pct_b = (close - bb_lower) / (bb_upper - bb_lower)

# -----------------------------------------------
# 6. ATR
# -----------------------------------------------
def calc_atr(df, period=14):
    h = df['High']
    l = df['Low']
    c = df['Close']
    prev_c = c.shift(1)
    tr = pd.concat([
        h - l,
        (h - prev_c).abs(),
        (l - prev_c).abs()
    ], axis=1).max(axis=1)
    return tr.rolling(period).mean()

atr14 = calc_atr(df, 14)

# -----------------------------------------------
# 7. ADX
# -----------------------------------------------
def calc_adx(df, period=14):
    h = df['High']
    l = df['Low']
    c = df['Close']
    prev_h = h.shift(1)
    prev_l = l.shift(1)
    prev_c = c.shift(1)

    plus_dm  = np.where((h - prev_h) > (prev_l - l), (h - prev_h).clip(lower=0), 0)
    minus_dm = np.where((prev_l - l) > (h - prev_h), (prev_l - l).clip(lower=0), 0)

    tr = pd.concat([h-l, (h-prev_c).abs(), (l-prev_c).abs()], axis=1).max(axis=1)

    plus_dm_s  = pd.Series(plus_dm,  index=df.index).rolling(period).mean()
    minus_dm_s = pd.Series(minus_dm, index=df.index).rolling(period).mean()
    tr_s       = tr.rolling(period).mean()

    plus_di  = 100 * plus_dm_s  / tr_s.replace(0, np.nan)
    minus_di = 100 * minus_dm_s / tr_s.replace(0, np.nan)
    dx       = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan)
    adx      = dx.rolling(period).mean()
    return adx, plus_di, minus_di

adx14, plus_di, minus_di = calc_adx(df, 14)

# -----------------------------------------------
# 8. Stochastic
# -----------------------------------------------
lo14 = low.rolling(14).min()
hi14 = high.rolling(14).max()
stoch_k = 100 * (close - lo14) / (hi14 - lo14).replace(0, np.nan)
stoch_d = stoch_k.rolling(3).mean()

# -----------------------------------------------
# 9. OBV
# -----------------------------------------------
obv = (np.sign(close.diff()) * vol).fillna(0).cumsum()

# -----------------------------------------------
# 10. RVOL
# -----------------------------------------------
avg_vol_20 = vol.rolling(20).mean()
rvol = vol / avg_vol_20

# -----------------------------------------------
# 11. Volume (latest)
# -----------------------------------------------
# -----------------------------------------------
# Current Values (latest bar)
# -----------------------------------------------
cur_close  = float(close.iloc[-1])
cur_sma20  = float(sma20.iloc[-1])
cur_sma50  = float(sma50.iloc[-1])
cur_sma200 = float(sma200.iloc[-1])
cur_rsi    = float(rsi14.iloc[-1])
cur_macd   = float(macd_line.iloc[-1])
cur_macdsig= float(signal_line.iloc[-1])
cur_macdh  = float(macd_hist.iloc[-1])
cur_adx    = float(adx14.iloc[-1])
cur_pdi    = float(plus_di.iloc[-1])
cur_mdi    = float(minus_di.iloc[-1])
cur_atr    = float(atr14.iloc[-1])
cur_bb_upper = float(bb_upper.iloc[-1])
cur_bb_mid   = float(bb_mid.iloc[-1])
cur_bb_lower = float(bb_lower.iloc[-1])
cur_bb_pctb  = float(bb_pct_b.iloc[-1])
cur_stoch_k  = float(stoch_k.iloc[-1])
cur_stoch_d  = float(stoch_d.iloc[-1])
cur_rvol     = float(rvol.iloc[-1])
cur_obv      = float(obv.iloc[-1])

# OBV trend (30-day slope)
obv_30d_slope = float(obv.iloc[-1] - obv.iloc[-30]) / 30
obv_trend_str = "rising" if obv_30d_slope > 0 else "falling"

# MACD crossover detection (last 5 bars)
macd_cross_signal = "NEUTRAL"
for i in range(1, 6):
    prev_h = float(macd_hist.iloc[-1-i])
    if cur_macdh > 0 and prev_h <= 0:
        macd_cross_signal = f"BULLISH_CROSSOVER_{i}D_AGO"
        break
    elif cur_macdh < 0 and prev_h >= 0:
        macd_cross_signal = f"BEARISH_CROSSOVER_{i}D_AGO"
        break
if macd_cross_signal == "NEUTRAL":
    macd_cross_signal = "BULLISH" if cur_macdh > 0 else "BEARISH"

# -----------------------------------------------
# 12. Support / Resistance (Swing High/Low)
# -----------------------------------------------
lookback = min(252, n)
sub = df.tail(lookback).copy()
sub_c = sub['Close']
sub_h = sub['High']
sub_l = sub['Low']

# fractal: swing high = local max within 5-bar window
swing_highs = []
swing_lows  = []
for i in range(5, len(sub)-5):
    if sub_h.iloc[i] == sub_h.iloc[i-5:i+6].max():
        swing_highs.append(float(sub_h.iloc[i]))
    if sub_l.iloc[i] == sub_l.iloc[i-5:i+6].min():
        swing_lows.append(float(sub_l.iloc[i]))

swing_highs = sorted(set([round(x, 2) for x in swing_highs]))
swing_lows  = sorted(set([round(x, 2) for x in swing_lows]))

# filter relevant: supports below current, resistance above
supports    = sorted([x for x in swing_lows  if x < cur_close], reverse=True)[:4]
resistances = sorted([x for x in swing_highs if x > cur_close])[:4]

# 52-week high/low
w52_high = float(high.tail(252).max())
w52_low  = float(low.tail(252).min())

# Fibonacci from recent swing
recent_low  = float(low.tail(120).min())
recent_high = float(high.tail(120).max())
fib_range   = recent_high - recent_low
fib_382 = round(recent_high - 0.382 * fib_range, 2)
fib_500 = round(recent_high - 0.500 * fib_range, 2)
fib_618 = round(recent_high - 0.618 * fib_range, 2)
fib_786 = round(recent_high - 0.786 * fib_range, 2)

# -----------------------------------------------
# 13. Trend Classification
# -----------------------------------------------
price_vs_sma200 = (cur_close - cur_sma200) / cur_sma200 * 100
sma50_vs_sma200 = (cur_sma50  - cur_sma200) / cur_sma200 * 100

# Check recent MA crossovers (last 10 days)
recent_golden_cross = False
recent_death_cross  = False
for i in range(1, 11):
    if i+1 <= n:
        prev_50  = float(sma50.iloc[-1-i])
        prev_200 = float(sma200.iloc[-1-i])
        if prev_50 < prev_200 and cur_sma50 > cur_sma200:
            recent_golden_cross = True
        if prev_50 > prev_200 and cur_sma50 < cur_sma200:
            recent_death_cross = True

if cur_adx < 15:
    trend_label = "SIDEWAYS_WEAK"
elif cur_adx < 20:
    trend_label = "SIDEWAYS"
elif cur_close > cur_sma200 and cur_sma50 > cur_sma200 and cur_adx > 25:
    if recent_golden_cross:
        trend_label = "TRANSITIONING_UP"
    else:
        trend_label = "UPTREND"
elif cur_close < cur_sma200 and cur_sma50 < cur_sma200 and cur_adx > 25:
    if recent_death_cross:
        trend_label = "TRANSITIONING_DOWN"
    else:
        trend_label = "DOWNTREND"
elif cur_close > cur_sma200:
    trend_label = "SIDEWAYS_ABOVE_200"
else:
    trend_label = "SIDEWAYS_BELOW_200"

# -----------------------------------------------
# 14. Weekly Trend (use weekly resampled data)
# -----------------------------------------------
df_w = df.resample('W').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna()
w_sma20  = df_w['Close'].rolling(20).mean()
w_sma50  = df_w['Close'].rolling(50).mean()
w_rsi    = calc_rsi(df_w['Close'], 14)

w_close_last  = float(df_w['Close'].iloc[-1])
w_sma20_last  = float(w_sma20.iloc[-1])
w_sma50_last  = float(w_sma50.iloc[-1])
w_rsi_last    = float(w_rsi.iloc[-1])

weekly_trend = "UP" if w_close_last > w_sma20_last > w_sma50_last else \
               "DOWN" if w_close_last < w_sma20_last else "SIDEWAYS"

# -----------------------------------------------
# 15. Trend Duration
# -----------------------------------------------
# Count consecutive days price > SMA200
trend_duration = 0
for i in range(1, n):
    idx = -i
    if trend_label in ("UPTREND","SIDEWAYS_ABOVE_200","TRANSITIONING_UP"):
        if float(close.iloc[idx]) > float(sma200.iloc[idx]):
            trend_duration += 1
        else:
            break
    else:
        if float(close.iloc[idx]) < float(sma200.iloc[idx]):
            trend_duration += 1
        else:
            break

# -----------------------------------------------
# 16. Technical Score
# -----------------------------------------------
# Trend strength (0-25)
if trend_label == "UPTREND" and cur_adx > 30:
    trend_score = 25
elif trend_label == "UPTREND" and cur_adx > 20:
    trend_score = 20
elif trend_label in ("SIDEWAYS_ABOVE_200","TRANSITIONING_UP"):
    trend_score = 14
elif trend_label == "SIDEWAYS":
    trend_score = 8
elif trend_label == "DOWNTREND":
    trend_score = 2
else:
    trend_score = 5

# Momentum alignment (0-20): RSI 40-65 = perfect for entry
if 40 <= cur_rsi <= 65:
    mom_score = 20
elif 35 <= cur_rsi < 40 or 65 < cur_rsi <= 70:
    mom_score = 14
elif cur_rsi < 35:
    mom_score = 10  # oversold — could bounce, but caution
elif cur_rsi > 70:
    mom_score = 6   # overbought
else:
    mom_score = 8

# MACD contribution
macd_bonus = 3 if "BULLISH" in macd_cross_signal else -2 if "BEARISH" in macd_cross_signal else 0
mom_score = min(20, mom_score + macd_bonus)

# Volume confirmation (0-15)
if cur_rvol > 1.5:
    vol_score = 15
elif cur_rvol > 1.2:
    vol_score = 11
elif cur_rvol > 0.8:
    vol_score = 7
else:
    vol_score = 3

# Pattern quality (0-15): Bollinger / price structure
if cur_bb_pctb < 0.3:  # near lower band → potential bounce
    pat_score = 13
elif 0.3 <= cur_bb_pctb <= 0.6:  # mid band
    pat_score = 10
elif cur_bb_pctb > 0.85:
    pat_score = 5
else:
    pat_score = 8

# S/R proximity (0-15): close to support = high score
if supports:
    nearest_sup = supports[0]
    pct_from_sup = (cur_close - nearest_sup) / nearest_sup * 100
    if pct_from_sup <= 1.5:
        sr_score = 15
    elif pct_from_sup <= 3.0:
        sr_score = 12
    elif pct_from_sup <= 5.0:
        sr_score = 8
    else:
        sr_score = 4
else:
    sr_score = 5

# Multi-timeframe alignment (0-10)
if weekly_trend == "UP" and "UP" in trend_label:
    mtf_score = 10
elif weekly_trend == "DOWN" and "DOWN" in trend_label:
    mtf_score = 0
elif weekly_trend == "SIDEWAYS":
    mtf_score = 5
else:
    mtf_score = 6

tech_score = trend_score + mom_score + vol_score + pat_score + sr_score + mtf_score
tech_score = min(100, max(0, tech_score))

# -----------------------------------------------
# 17. Entry Zone & Stop Loss
# -----------------------------------------------
# For dividend investor: entry at or near support, stop = 2× ATR below entry
if supports:
    entry_low  = round(supports[0] * 0.98, 2)  # slightly below nearest support
    entry_high = round(supports[0] * 1.025, 2)
else:
    entry_low  = round(cur_close * 0.97, 2)
    entry_high = round(cur_close * 1.005, 2)

entry_mid  = (entry_low + entry_high) / 2
stop_loss  = round(entry_mid - 2.0 * cur_atr, 2)

# Target: 12m for dividend investor (P/B re-rating toward 1.0 + dividend)
# SCB current P/B = 0.92, fair P/B ~1.0-1.1 → upside ~8-20%
# Plus 8.36% dividend = total return potential
if resistances:
    target_12m = round(resistances[1] if len(resistances) > 1 else resistances[0] * 1.05, 2)
else:
    target_12m = round(cur_close * 1.15, 2)  # 15% price upside + div

rr_ratio = round((target_12m - entry_mid) / (entry_mid - stop_loss), 2) if entry_mid > stop_loss else 0

# -----------------------------------------------
# 18. Entry Timing Signal
# -----------------------------------------------
if trend_label in ("DOWNTREND","SIDEWAYS_BELOW_200"):
    entry_timing = "AVOID"
elif cur_rsi > 70:
    entry_timing = "WAIT_PULLBACK"
elif cur_adx < 15:
    entry_timing = "WAIT_PULLBACK"
elif 40 <= cur_rsi <= 65 and cur_close > cur_sma200:
    entry_timing = "NOW"
elif cur_rsi < 40 and cur_close > cur_sma50:
    entry_timing = "NOW"  # oversold bounce + trend ok
else:
    entry_timing = "WAIT_PULLBACK"

# -----------------------------------------------
# 19. Key Pattern Detection
# -----------------------------------------------
# Check if price is consolidating near MA50 (flag-like)
price_range_20 = float((close.tail(20).max() - close.tail(20).min()) / close.tail(20).mean() * 100)
patterns = []
if price_range_20 < 5:
    patterns.append("Tight_Consolidation_Near_MA50")
if cur_bb_pctb < 0.25:
    patterns.append("Near_BB_Lower_Bounce")
if cur_rsi < 40 and float(rsi14.iloc[-5]) > 45:
    patterns.append("RSI_Oversold_Pullback")
# Check for double bottom (price within 2% of 60d low twice)
low_60 = float(low.tail(60).min())
times_near_low = sum(1 for x in low.tail(60) if abs(float(x) - low_60)/low_60 < 0.02)
if times_near_low >= 2:
    patterns.append("Potential_Double_Bottom")

key_pattern = ", ".join(patterns) if patterns else "No_Clear_Pattern_Consolidation"

# -----------------------------------------------
# Print Summary
# -----------------------------------------------
print(f"\n=== SCB.BK Technical Summary ===")
print(f"Current Price    : {cur_close:.2f} THB")
print(f"SMA20/50/200     : {cur_sma20:.2f} / {cur_sma50:.2f} / {cur_sma200:.2f}")
print(f"Trend (daily)    : {trend_label}")
print(f"Trend (weekly)   : {weekly_trend}")
print(f"Trend duration   : {trend_duration} days")
print(f"RSI(14)          : {cur_rsi:.1f}")
print(f"MACD Signal      : {macd_cross_signal}")
print(f"ADX(14)          : {cur_adx:.1f} | +DI {cur_pdi:.1f} | -DI {cur_mdi:.1f}")
print(f"ATR(14)          : {cur_atr:.2f}")
print(f"Stoch K/D        : {cur_stoch_k:.1f} / {cur_stoch_d:.1f}")
print(f"BB %B            : {cur_bb_pctb:.3f} (upper={cur_bb_upper:.2f} lower={cur_bb_lower:.2f})")
print(f"RVOL             : {cur_rvol:.2f}x")
print(f"OBV trend        : {obv_trend_str}")
print(f"52w High/Low     : {w52_high:.2f} / {w52_low:.2f}")
print(f"Weekly RSI       : {w_rsi_last:.1f}")
print(f"Supports         : {supports}")
print(f"Resistances      : {resistances}")
print(f"Fib 38.2/50/61.8 : {fib_382} / {fib_500} / {fib_618}")
print(f"Entry Zone       : {entry_low} - {entry_high}")
print(f"Stop Loss        : {stop_loss} (2.0xATR below entry mid)")
print(f"Target 12m       : {target_12m}")
print(f"R/R Ratio        : {rr_ratio}")
print(f"Technical Score  : {tech_score}/100")
print(f"Entry Timing     : {entry_timing}")
print(f"Key Pattern      : {key_pattern}")
print(f"\nScore Breakdown  :")
print(f"  Trend(0-25)={trend_score}  Momentum(0-20)={mom_score}  Volume(0-15)={vol_score}")
print(f"  Pattern(0-15)={pat_score}  S/R(0-15)={sr_score}  MTF(0-10)={mtf_score}")

# -----------------------------------------------
# 20. Build JSON output
# -----------------------------------------------
output = {
    "ticker": "SCB.BK",
    "trend": trend_label,
    "weekly_trend": weekly_trend,
    "rsi_14": round(cur_rsi, 1),
    "weekly_rsi_14": round(w_rsi_last, 1),
    "macd_signal": macd_cross_signal,
    "adx_14": round(cur_adx, 1),
    "atr_14": round(cur_atr, 2),
    "stoch_k": round(cur_stoch_k, 1),
    "bb_pct_b": round(cur_bb_pctb, 3),
    "current_price": round(cur_close, 2),
    "sma_20": round(cur_sma20, 2),
    "sma_50": round(cur_sma50, 2),
    "sma_200": round(cur_sma200, 2),
    "w52_high": round(w52_high, 2),
    "w52_low": round(w52_low, 2),
    "support_1": supports[0] if len(supports) > 0 else None,
    "support_2": supports[1] if len(supports) > 1 else None,
    "resistance_1": resistances[0] if len(resistances) > 0 else None,
    "resistance_2": resistances[1] if len(resistances) > 1 else None,
    "fib_382": fib_382,
    "fib_500": fib_500,
    "fib_618": fib_618,
    "entry_zone_low": entry_low,
    "entry_zone_high": entry_high,
    "stop_loss": stop_loss,
    "stop_loss_basis": f"2.0 x ATR(14)={cur_atr:.2f} below entry midpoint {entry_mid:.2f}",
    "target_12m": target_12m,
    "risk_reward_ratio": rr_ratio,
    "technical_score": tech_score,
    "score_breakdown": {
        "trend_strength_25": trend_score,
        "momentum_alignment_20": mom_score,
        "volume_confirmation_15": vol_score,
        "pattern_quality_15": pat_score,
        "sr_proximity_15": sr_score,
        "multitimeframe_alignment_10": mtf_score
    },
    "entry_timing": entry_timing,
    "key_pattern": key_pattern,
    "rvol": round(cur_rvol, 2),
    "obv_trend": obv_trend_str,
    "trend_duration_days": trend_duration,
    "price_vs_sma200_pct": round(price_vs_sma200, 2),
    "sources": [
        {
            "type": "price_data",
            "provider": "Yahoo Finance (yfinance fallback)",
            "ticker": "SCB.BK",
            "period": f"{df.index[0].date()} to {df.index[-1].date()}",
            "rows": len(df),
            "note": "fallback per project rules; primary = Settrade Open API"
        },
        {
            "type": "fundamentals",
            "provider": "Screener cache",
            "file": "dividend_screener_set_result_20260527.json",
            "data_date": "2026-05-26/27"
        }
    ]
}

print("\n--- JSON ---")
print(json.dumps(output, indent=2, ensure_ascii=False))

# Save
with open('d:/learining-space/stock-ai-team/data/cache/SCB_BK_technical_2026-05-27.json', 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2, ensure_ascii=False)
print("\nSaved to SCB_BK_technical_2026-05-27.json")
