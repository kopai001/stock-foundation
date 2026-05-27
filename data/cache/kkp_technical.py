"""
KKP.BK Technical Analysis — 2026-05-27
Uses yfinance (fallback per CLAUDE.md) + ta library
"""
import json
import warnings
warnings.filterwarnings("ignore")

import yfinance as yf
import pandas as pd
import numpy as np
from ta.trend import SMAIndicator, EMAIndicator, MACD, ADXIndicator, IchimokuIndicator
from ta.momentum import RSIIndicator, StochasticOscillator, WilliamsRIndicator, ROCIndicator
from ta.volatility import BollingerBands, AverageTrueRange
from ta.volume import OnBalanceVolumeIndicator, MFIIndicator
from datetime import datetime, timezone, timedelta

TICKER = "KKP.BK"
ANALYSIS_DATE = "2026-05-27"

# ---- 1. Fetch data ----
print(f"[INFO] Fetching {TICKER} daily data (2 years)...", flush=True)
raw = yf.download(TICKER, period="2y", interval="1d", auto_adjust=True, progress=False)

if raw.empty:
    print("[ERROR] No data returned from yfinance")
    exit(1)

# Flatten MultiIndex if present
if isinstance(raw.columns, pd.MultiIndex):
    raw.columns = raw.columns.get_level_values(0)

df = raw.copy()
df.index = pd.to_datetime(df.index)
df = df.dropna(subset=["Close"])
print(f"[INFO] Got {len(df)} daily rows, from {df.index[0].date()} to {df.index[-1].date()}")

close = df["Close"]
high  = df["High"]
low   = df["Low"]
volume = df["Volume"]

current_price = float(close.iloc[-1])
prev_close    = float(close.iloc[-2])
change_pct    = (current_price - prev_close) / prev_close * 100

# ---- 2. Trend Indicators ----
sma20  = SMAIndicator(close, window=20).sma_indicator()
sma50  = SMAIndicator(close, window=50).sma_indicator()
sma100 = SMAIndicator(close, window=100).sma_indicator()
sma200 = SMAIndicator(close, window=200).sma_indicator()
ema12  = EMAIndicator(close, window=12).ema_indicator()
ema26  = EMAIndicator(close, window=26).ema_indicator()

macd_obj   = MACD(close, window_slow=26, window_fast=12, window_sign=9)
macd_line  = macd_obj.macd()
macd_signal_line = macd_obj.macd_signal()
macd_hist  = macd_obj.macd_diff()

adx_obj    = ADXIndicator(high, low, close, window=14)
adx        = adx_obj.adx()
adx_pos    = adx_obj.adx_pos()
adx_neg    = adx_obj.adx_neg()

# Parabolic SAR (manual simple approximation)
atr_obj    = AverageTrueRange(high, low, close, window=14)
atr        = atr_obj.average_true_range()

# ---- 3. Momentum ----
rsi_obj = RSIIndicator(close, window=14)
rsi     = rsi_obj.rsi()

stoch_obj = StochasticOscillator(high, low, close, window=14, smooth_window=3)
stoch_k   = stoch_obj.stoch()
stoch_d   = stoch_obj.stoch_signal()

williams_r = WilliamsRIndicator(high, low, close, lbp=14).williams_r()
roc        = ROCIndicator(close, window=10).roc()

# ---- 4. Volatility ----
bb_obj     = BollingerBands(close, window=20, window_dev=2)
bb_upper   = bb_obj.bollinger_hband()
bb_lower   = bb_obj.bollinger_lband()
bb_mid     = bb_obj.bollinger_mavg()
bb_pct_b   = bb_obj.bollinger_pband()

# ---- 5. Volume ----
obv        = OnBalanceVolumeIndicator(close, volume).on_balance_volume()
mfi        = MFIIndicator(high, low, close, volume, window=14).money_flow_index()

avg_vol_20 = float(volume.rolling(20).mean().iloc[-1])
rvol       = float(volume.iloc[-1]) / avg_vol_20 if avg_vol_20 > 0 else 1.0

# ---- 6. Extract latest values ----
n = -1  # latest
v_sma20   = float(sma20.iloc[n])
v_sma50   = float(sma50.iloc[n])
v_sma100  = float(sma100.iloc[n])
v_sma200  = float(sma200.iloc[n])
v_ema12   = float(ema12.iloc[n])
v_ema26   = float(ema26.iloc[n])
v_macd    = float(macd_line.iloc[n])
v_macd_sig= float(macd_signal_line.iloc[n])
v_macd_hist = float(macd_hist.iloc[n])
v_adx     = float(adx.iloc[n])
v_adx_pos = float(adx_pos.iloc[n])
v_adx_neg = float(adx_neg.iloc[n])
v_atr     = float(atr.iloc[n])
v_rsi     = float(rsi.iloc[n])
v_stoch_k = float(stoch_k.iloc[n])
v_stoch_d = float(stoch_d.iloc[n])
v_williams= float(williams_r.iloc[n])
v_roc     = float(roc.iloc[n])
v_bb_upper= float(bb_upper.iloc[n])
v_bb_lower= float(bb_lower.iloc[n])
v_bb_mid  = float(bb_mid.iloc[n])
v_bb_pctb = float(bb_pct_b.iloc[n])
v_obv_prev= float(obv.iloc[-6])
v_obv_now = float(obv.iloc[n])
v_mfi     = float(mfi.iloc[n])

# OBV trend (5-day slope)
obv_5d_slope = (v_obv_now - float(obv.iloc[-6])) / 5
obv_trend = "rising" if obv_5d_slope > 0 else "falling"

# ---- 7. MACD crossover detection ----
macd_cross_days_ago = None
for i in range(1, 20):
    prev_diff = float(macd_line.iloc[-(i+1)]) - float(macd_signal_line.iloc[-(i+1)])
    curr_diff = float(macd_line.iloc[-i])     - float(macd_signal_line.iloc[-i])
    if prev_diff < 0 and curr_diff > 0:
        macd_cross_days_ago = i
        macd_cross_type = "bullish"
        break
    elif prev_diff > 0 and curr_diff < 0:
        macd_cross_days_ago = i
        macd_cross_type = "bearish"
        break

if macd_cross_days_ago is None:
    if v_macd > v_macd_sig:
        macd_signal_str = "BULLISH"
    else:
        macd_signal_str = "BEARISH"
else:
    macd_signal_str = f"{macd_cross_type.upper()}_CROSSOVER_{macd_cross_days_ago}D_AGO"

# ---- 8. Trend Classification ----
price_vs_sma200 = (current_price - v_sma200) / v_sma200 * 100
price_vs_sma50  = (current_price - v_sma50) / v_sma50 * 100

# Check SMA50/SMA200 cross history (golden/death)
golden_cross = bool(v_sma50 > v_sma200)
sma_bullish  = bool(v_sma20 > v_sma50 > v_sma200)

if current_price > v_sma200 and v_sma50 > v_sma200 and v_adx > 20:
    trend = "UP"
elif current_price < v_sma200 and v_sma50 < v_sma200 and v_adx > 20:
    trend = "DOWN"
elif v_adx < 18:
    trend = "SIDEWAYS"
else:
    if current_price > v_sma200:
        trend = "UP"
    else:
        trend = "DOWN"

# Weekly trend proxy (using 5-period blocks of daily data)
weekly_closes = close.resample("W").last().dropna()
if len(weekly_closes) >= 52:
    wk_sma10 = weekly_closes.rolling(10).mean().iloc[-1]
    wk_sma20 = weekly_closes.rolling(20).mean().iloc[-1]
    wk_price = float(weekly_closes.iloc[-1])
    weekly_trend = "UP" if wk_price > wk_sma20 else "DOWN" if wk_price < wk_sma20 else "NEUTRAL"
else:
    weekly_trend = "INSUFFICIENT_DATA"

# ---- 9. Support/Resistance via swing highs/lows ----
def find_swing_levels(series, window=10, n_levels=5):
    highs = []
    lows  = []
    vals  = series.values
    for i in range(window, len(vals) - window):
        if vals[i] == max(vals[i-window:i+window+1]):
            highs.append(round(float(vals[i]), 2))
        if vals[i] == min(vals[i-window:i+window+1]):
            lows.append(round(float(vals[i]), 2))
    # Cluster nearby levels (within 1%)
    def cluster(levels, tol=0.01):
        levels = sorted(set(levels))
        clustered = []
        i = 0
        while i < len(levels):
            group = [levels[i]]
            j = i + 1
            while j < len(levels) and abs(levels[j] - levels[i]) / levels[i] < tol:
                group.append(levels[j])
                j += 1
            clustered.append(round(sum(group)/len(group), 2))
            i = j
        return clustered
    return cluster(highs)[-n_levels:], cluster(lows)[:n_levels]

swing_highs, swing_lows = find_swing_levels(close.iloc[-252:])

# 52-week high/low
w52_high = float(high.iloc[-252:].max())
w52_low  = float(low.iloc[-252:].min())

# Fibonacci retracement from 52w low to 52w high
fib_range = w52_high - w52_low
fib_levels = {
    "fib_23.6": round(w52_high - 0.236 * fib_range, 2),
    "fib_38.2": round(w52_high - 0.382 * fib_range, 2),
    "fib_50.0": round(w52_high - 0.500 * fib_range, 2),
    "fib_61.8": round(w52_high - 0.618 * fib_range, 2),
    "fib_78.6": round(w52_high - 0.786 * fib_range, 2),
}

# Build support/resistance lists
resistances = sorted([r for r in swing_highs if r > current_price])[:3]
supports    = sorted([s for s in swing_lows if s < current_price], reverse=True)[:3]

# Add fib levels to support
for fv in fib_levels.values():
    if fv < current_price and fv not in supports:
        supports.append(fv)
supports = sorted(supports, reverse=True)[:4]

# Add 52w high as resistance
if w52_high > current_price and w52_high not in resistances:
    resistances.insert(0, w52_high)
resistances = sorted(resistances)[:3]

# Nearest levels
nearest_support    = supports[0] if supports else current_price * 0.95
nearest_resistance = resistances[0] if resistances else current_price * 1.05
support_dist_pct   = (nearest_support - current_price) / current_price * 100
resistance_dist_pct= (nearest_resistance - current_price) / current_price * 100

# ---- 10. ATR-based Stop Loss ----
# For dividend investor: use 2.0x ATR (conservative)
atr_multiplier = 2.0
stop_loss = round(current_price - atr_multiplier * v_atr, 2)
# Also check: must not be above nearest_support (use lower of the two)
stop_loss = round(min(stop_loss, nearest_support * 0.99), 2)

# ---- 11. BB Position ----
if current_price > v_bb_upper:
    bb_position = "ABOVE_UPPER"
elif current_price > v_bb_mid:
    bb_position = "UPPER_HALF"
elif current_price > v_bb_lower:
    bb_position = "LOWER_HALF"
else:
    bb_position = "BELOW_LOWER"

# ---- 12. Pattern Detection (heuristic) ----
patterns = []

# Check for Bullish/Bearish divergence RSI
rsi_window = rsi.iloc[-20:]
close_window = close.iloc[-20:]
if (close_window.iloc[-1] < close_window.iloc[0]) and (rsi_window.iloc[-1] > rsi_window.iloc[0]):
    patterns.append({"name": "Bullish RSI Divergence", "confidence": 0.60, "type": "bullish"})
elif (close_window.iloc[-1] > close_window.iloc[0]) and (rsi_window.iloc[-1] < rsi_window.iloc[0]):
    patterns.append({"name": "Bearish RSI Divergence", "confidence": 0.60, "type": "bearish"})

# Double bottom check (last 60 days)
low_60 = low.iloc[-60:]
close_60 = close.iloc[-60:]
min_idx = low_60.argmin()
if 10 < min_idx < 50:
    left_low  = float(low_60.iloc[:min_idx].min())
    right_low = float(low_60.iloc[min_idx:].min())
    if abs(left_low - right_low) / left_low < 0.03:
        patterns.append({"name": "Double Bottom (60d)", "confidence": 0.55, "type": "bullish",
                         "note": f"bases near {round((left_low+right_low)/2,2)}"})

# Consolidation / tight range (last 15 days)
range_15 = (float(high.iloc[-15:].max()) - float(low.iloc[-15:].min())) / float(close.iloc[-15].mean())
if range_15 < 0.05:
    patterns.append({"name": "Tight Consolidation (15d)", "confidence": 0.65, "type": "neutral",
                     "note": f"range {round(range_15*100,1)}% — potential breakout setup"})

# Price near 52w low (within 10%) = oversold opportunity
if (current_price - w52_low) / w52_low < 0.10:
    patterns.append({"name": "Near 52-Week Low", "confidence": 0.70, "type": "bullish_for_value",
                     "note": "Price within 10% of 52w low — value entry zone"})

# SMA alignment check
if v_sma20 > v_sma50 and v_sma50 > v_sma200:
    patterns.append({"name": "Bullish MA Alignment (20>50>200)", "confidence": 0.75, "type": "bullish"})
elif v_sma20 < v_sma50 and v_sma50 < v_sma200:
    patterns.append({"name": "Bearish MA Alignment (20<50<200)", "confidence": 0.75, "type": "bearish"})

# ---- 13. Entry Zone for Dividend Investor ----
# Strategy: buy near support, with room for dividend yield cushion
# Entry zone = nearest_support to (nearest_support + 0.5 * ATR)
entry_low  = round(nearest_support, 2)
entry_high = round(nearest_support + 0.8 * v_atr, 2)

# If price is already IN the entry zone or below resistance_dist < 3%
if current_price <= entry_high * 1.01:
    entry_timing = "NOW"
elif current_price <= entry_high * 1.05:
    entry_timing = "NOW"  # close enough
elif support_dist_pct > -3.0:
    entry_timing = "WAIT_PULLBACK"
else:
    entry_timing = "WAIT_PULLBACK"

# Override if RSI overbought > 75
if v_rsi > 75:
    entry_timing = "WAIT_PULLBACK"
# Override if ADX < 15 (no clear trend)
if v_adx < 15:
    entry_timing = "WAIT_PULLBACK"

# ---- 14. 12-month Price Target ----
# Use nearest resistance as T1, then fib extension
# Conservative: nearest_resistance + same distance
if len(resistances) >= 2:
    target_12m = round(resistances[1], 2)
else:
    target_12m = round(current_price * 1.15, 2)

# ---- 15. Technical Score (0-100) ----

# Trend strength (25 pts)
if trend == "UP" and sma_bullish:
    trend_pts = 25
elif trend == "UP":
    trend_pts = 18
elif trend == "SIDEWAYS":
    trend_pts = 10
else:
    trend_pts = 5

# Momentum alignment (20 pts)
mom_pts = 0
if 40 <= v_rsi <= 65:
    mom_pts += 8   # sweet spot for entry
elif 65 < v_rsi <= 75:
    mom_pts += 4   # ok but extended
elif v_rsi > 75:
    mom_pts += 0   # overbought
else:
    mom_pts += 6   # oversold = possible value entry

if v_macd > v_macd_sig:
    mom_pts += 7
if v_stoch_k > v_stoch_d and v_stoch_k < 80:
    mom_pts += 5

# Volume confirmation (15 pts)
vol_pts = 0
if obv_trend == "rising":
    vol_pts += 8
if v_mfi >= 40 and v_mfi <= 70:
    vol_pts += 5  # healthy flow
elif v_mfi > 70:
    vol_pts += 2
elif v_mfi < 30:
    vol_pts += 6  # oversold MFI = accumulation
if rvol >= 1.2:
    vol_pts += 2

# Pattern quality (15 pts)
bullish_patterns = [p for p in patterns if "bullish" in p.get("type","")]
bearish_patterns = [p for p in patterns if "bearish" in p.get("type","")]
if len(bullish_patterns) >= 2:
    pat_pts = 12
elif len(bullish_patterns) == 1:
    pat_pts = 8
elif len(bearish_patterns) >= 1:
    pat_pts = 2
else:
    pat_pts = 5

# Support/Resistance proximity (15 pts)
sr_pts = 0
if abs(support_dist_pct) < 2.0:
    sr_pts = 15   # very close to support
elif abs(support_dist_pct) < 4.0:
    sr_pts = 10
elif abs(support_dist_pct) < 6.0:
    sr_pts = 5
else:
    sr_pts = 2

# Multi-timeframe alignment (10 pts)
mtf_pts = 0
if trend == "UP" and weekly_trend == "UP":
    mtf_pts = 10
elif trend == weekly_trend:
    mtf_pts = 7
else:
    mtf_pts = 3

technical_score = trend_pts + mom_pts + vol_pts + pat_pts + sr_pts + mtf_pts

# Key pattern (top one)
key_pattern = patterns[0]["name"] if patterns else "No clear pattern"

# ---- 16. Build output ----
output = {
    "agent": "technical-analyst",
    "ticker": TICKER,
    "timestamp": f"{ANALYSIS_DATE}T09:00:00+07:00",
    "data_freshness": str(df.index[-1].date()),
    "ticker": TICKER,
    "trend": trend,
    "weekly_trend": weekly_trend,
    "rsi_14": round(v_rsi, 1),
    "macd_signal": macd_signal_str,
    "adx": round(v_adx, 1),
    "current_price": round(current_price, 2),
    "change_pct_1d": round(change_pct, 2),
    "sma_20": round(v_sma20, 2),
    "sma_50": round(v_sma50, 2),
    "sma_200": round(v_sma200, 2),
    "price_vs_sma200_pct": round(price_vs_sma200, 1),
    "atr_14": round(v_atr, 2),
    "bb_position": bb_position,
    "bb_pct_b": round(v_bb_pctb, 3),
    "stoch_k": round(v_stoch_k, 1),
    "stoch_d": round(v_stoch_d, 1),
    "williams_r": round(v_williams, 1),
    "roc_10": round(v_roc, 2),
    "mfi_14": round(v_mfi, 1),
    "obv_trend": obv_trend,
    "rvol": round(rvol, 2),
    "w52_high": round(w52_high, 2),
    "w52_low": round(w52_low, 2),
    "fibonacci": fib_levels,
    "resistance_levels": resistances,
    "support_levels": supports,
    "support_1": supports[0] if len(supports) > 0 else None,
    "support_2": supports[1] if len(supports) > 1 else None,
    "resistance_1": resistances[0] if len(resistances) > 0 else None,
    "nearest_support_dist_pct": round(support_dist_pct, 2),
    "nearest_resistance_dist_pct": round(resistance_dist_pct, 2),
    "entry_zone_low": entry_low,
    "entry_zone_high": entry_high,
    "stop_loss": stop_loss,
    "stop_loss_basis": f"{atr_multiplier}x ATR(14)={round(v_atr,2)} below entry, capped at 1% below nearest support",
    "target_12m": target_12m,
    "technical_score": min(100, technical_score),
    "score_breakdown": {
        "trend_strength_25": trend_pts,
        "momentum_20": mom_pts,
        "volume_15": vol_pts,
        "pattern_15": pat_pts,
        "sr_proximity_15": sr_pts,
        "mtf_alignment_10": mtf_pts,
    },
    "entry_timing": entry_timing,
    "key_pattern": key_pattern,
    "patterns_detected": patterns,
    "sources": [
        {
            "type": "price_data",
            "provider": "Yahoo Finance (yfinance)",
            "ticker": TICKER,
            "period": f"{df.index[0].date()} to {df.index[-1].date()}",
            "rows": len(df),
            "note": "Fallback source per CLAUDE.md; primary = Settrade Open API"
        }
    ],
    "limitations": [
        "yfinance fallback — primary source is Settrade Open API",
        "4h timeframe not available for SET; daily + weekly proxy used",
        "Pattern detection is heuristic — may have false positives",
        "ADX and momentum signals may lag on low-liquidity days",
        "Dividend timing (XD date) not factored into technical entry"
    ]
}

print(json.dumps(output, indent=2, ensure_ascii=False, default=str))
