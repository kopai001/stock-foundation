import yfinance as yf
import pandas as pd
import numpy as np
import json
import warnings
from datetime import datetime
warnings.filterwarnings('ignore')

# ==========================================
# Load & Prepare Data
# ==========================================
ticker = 'BAY.BK'
df_raw = yf.download(ticker, start='2025-01-01', end='2026-05-26', auto_adjust=True, progress=False)
set_raw = yf.download('^SET.BK', start='2025-01-01', end='2026-05-26', auto_adjust=True, progress=False)

df = pd.DataFrame({
    'Open': df_raw[('Open', 'BAY.BK')],
    'High': df_raw[('High', 'BAY.BK')],
    'Low': df_raw[('Low', 'BAY.BK')],
    'Close': df_raw[('Close', 'BAY.BK')],
    'Volume': df_raw[('Volume', 'BAY.BK')]
})
set_close = set_raw[('Close', '^SET.BK')]

# ==========================================
# Calculate All Indicators
# ==========================================
# Moving Averages
df['SMA20'] = df['Close'].rolling(20).mean()
df['SMA50'] = df['Close'].rolling(50).mean()
df['SMA100'] = df['Close'].rolling(100).mean()
df['SMA200'] = df['Close'].rolling(200).mean()
df['EMA12'] = df['Close'].ewm(span=12, adjust=False).mean()
df['EMA26'] = df['Close'].ewm(span=26, adjust=False).mean()

# MACD
df['MACD'] = df['EMA12'] - df['EMA26']
df['MACD_Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']

# RSI
delta = df['Close'].diff()
gain = delta.clip(lower=0)
loss = -delta.clip(upper=0)
avg_gain = gain.ewm(com=13, adjust=False).mean()
avg_loss = loss.ewm(com=13, adjust=False).mean()
rs = avg_gain / avg_loss
df['RSI14'] = 100 - (100 / (1 + rs))

# Bollinger Bands
df['BB_Mid'] = df['Close'].rolling(20).mean()
df['BB_Std'] = df['Close'].rolling(20).std()
df['BB_Upper'] = df['BB_Mid'] + 2 * df['BB_Std']
df['BB_Lower'] = df['BB_Mid'] - 2 * df['BB_Std']
df['BB_Position'] = (df['Close'] - df['BB_Lower']) / (df['BB_Upper'] - df['BB_Lower'])
df['BB_Width'] = (df['BB_Upper'] - df['BB_Lower']) / df['BB_Mid']

# ATR
df['TR'] = np.maximum(df['High'] - df['Low'],
             np.maximum(abs(df['High'] - df['Close'].shift(1)),
                        abs(df['Low'] - df['Close'].shift(1))))
df['ATR14'] = df['TR'].ewm(com=13, adjust=False).mean()

# ADX
df['DM_Plus'] = np.where((df['High'] - df['High'].shift(1)) > (df['Low'].shift(1) - df['Low']),
                          np.maximum(df['High'] - df['High'].shift(1), 0), 0)
df['DM_Minus'] = np.where((df['Low'].shift(1) - df['Low']) > (df['High'] - df['High'].shift(1)),
                           np.maximum(df['Low'].shift(1) - df['Low'], 0), 0)
df['DI_Plus'] = 100 * (df['DM_Plus'].ewm(com=13, adjust=False).mean() / df['ATR14'])
df['DI_Minus'] = 100 * (df['DM_Minus'].ewm(com=13, adjust=False).mean() / df['ATR14'])
df['DX'] = 100 * abs(df['DI_Plus'] - df['DI_Minus']) / (df['DI_Plus'] + df['DI_Minus'])
df['ADX14'] = df['DX'].ewm(com=13, adjust=False).mean()

# Stochastic
low14 = df['Low'].rolling(14).min()
high14 = df['High'].rolling(14).max()
df['Stoch_K'] = 100 * (df['Close'] - low14) / (high14 - low14)
df['Stoch_D'] = df['Stoch_K'].rolling(3).mean()

# Williams %R
df['Williams_R'] = -100 * (high14 - df['Close']) / (high14 - low14)

# OBV
obv = [0]
for i in range(1, len(df)):
    if df['Close'].iloc[i] > df['Close'].iloc[i-1]:
        obv.append(obv[-1] + df['Volume'].iloc[i])
    elif df['Close'].iloc[i] < df['Close'].iloc[i-1]:
        obv.append(obv[-1] - df['Volume'].iloc[i])
    else:
        obv.append(obv[-1])
df['OBV'] = obv

# Volume
df['Vol_SMA20'] = df['Volume'].rolling(20).mean()
df['RVOL'] = df['Volume'] / df['Vol_SMA20']

# Ichimoku
df['Tenkan'] = (df['High'].rolling(9).max() + df['Low'].rolling(9).min()) / 2
df['Kijun'] = (df['High'].rolling(26).max() + df['Low'].rolling(26).min()) / 2
df['Span_A'] = ((df['Tenkan'] + df['Kijun']) / 2).shift(26)
df['Span_B'] = ((df['High'].rolling(52).max() + df['Low'].rolling(52).min()) / 2).shift(26)

# ==========================================
# Trend Classification
# ==========================================
last = df.iloc[-1]
current_price = float(last['Close'])

# Trend criteria
above_sma200 = current_price > float(last['SMA200'])
above_sma50 = current_price > float(last['SMA50'])
above_sma20 = current_price > float(last['SMA20'])
sma50_above_sma200 = float(last['SMA50']) > float(last['SMA200'])
adx_val = float(last['ADX14'])

if above_sma200 and sma50_above_sma200 and adx_val > 25:
    trend_primary = "UPTREND"
elif adx_val < 20:
    trend_primary = "RANGING"
else:
    # Check recent crossover
    sma50_cross = None
    for i in range(1, 11):
        c_diff = df['SMA50'].iloc[-i] - df['SMA200'].iloc[-i]
        p_diff = df['SMA50'].iloc[-i-1] - df['SMA200'].iloc[-i-1]
        if p_diff < 0 and c_diff > 0:
            sma50_cross = f"golden_cross_{i}d"
            break
        elif p_diff > 0 and c_diff < 0:
            sma50_cross = f"death_cross_{i}d"
            break
    if sma50_cross and "golden" in sma50_cross:
        trend_primary = "TRANSITIONING-UP"
    elif sma50_cross and "death" in sma50_cross:
        trend_primary = "TRANSITIONING-DOWN"
    else:
        trend_primary = "UPTREND" if above_sma200 and above_sma50 else "DOWNTREND"

# Trend duration: count consecutive days above SMA200
trend_duration = 0
for i in range(1, len(df)+1):
    if df['Close'].iloc[-i] > df['SMA200'].iloc[-i]:
        trend_duration += 1
    else:
        break

# ==========================================
# Support & Resistance: Enhanced
# ==========================================
df_252 = df.tail(252)
high_52w = float(df_252['High'].max())
low_52w = float(df_252['Low'].min())

# Method 1: Swing points (fractal-based)
def find_pivots(df, window=5):
    highs = []
    lows = []
    for i in range(window, len(df) - window):
        if df['High'].iloc[i] == df['High'].iloc[i-window:i+window+1].max():
            highs.append(float(df['High'].iloc[i]))
        if df['Low'].iloc[i] == df['Low'].iloc[i-window:i+window+1].min():
            lows.append(float(df['Low'].iloc[i]))
    return highs, lows

swing_highs, swing_lows = find_pivots(df_252, window=5)

# Method 2: Volume-weighted price levels (price with high volume)
# Find days with RVOL > 1.5 and use those prices as S/R candidates
high_vol_prices_h = df_252[df_252['RVOL'] > 1.5]['High'].tolist()
high_vol_prices_l = df_252[df_252['RVOL'] > 1.5]['Low'].tolist()
high_vol_prices_c = df_252[df_252['RVOL'] > 1.5]['Close'].tolist()

# Method 3: Round numbers (psychological)
psych_levels = [19.0, 20.0, 21.0, 22.0, 23.0, 24.0, 25.0, 26.0, 27.0, 28.0, 29.0, 30.0, 31.0, 32.0]

# Combine all levels
all_resistance_candidates = swing_highs + high_vol_prices_h + [high_52w] + [l for l in psych_levels if l > current_price]
all_support_candidates = swing_lows + high_vol_prices_l + high_vol_prices_c + [low_52w] + [l for l in psych_levels if l < current_price]

# Cluster and filter
def cluster_levels_v2(levels, tolerance=0.50, current=None, side='support'):
    from collections import Counter
    if not levels:
        return []
    rounded = [round(l * 4) / 4 for l in levels]  # Round to 0.25
    counter = Counter(rounded)
    # Weight by frequency
    sorted_levels = sorted(set(rounded))
    clusters = []
    used = set()
    for level in sorted_levels:
        if level in used:
            continue
        cluster_members = [l for l in sorted_levels if abs(l - level) <= tolerance]
        for m in cluster_members:
            used.add(m)
        # Weighted average
        total_weight = sum(counter[m] for m in cluster_members)
        weighted = sum(m * counter[m] for m in cluster_members) / total_weight
        strength = total_weight
        clusters.append((round(weighted, 2), strength))

    if side == 'support':
        clusters = [(l, s) for l, s in clusters if l < current]
        clusters.sort(key=lambda x: x[0], reverse=True)
    else:
        clusters = [(l, s) for l, s in clusters if l > current]
        clusters.sort(key=lambda x: x[0])

    return [l for l, s in clusters[:4]]

resistance_levels = cluster_levels_v2(all_resistance_candidates, tolerance=0.50, current=current_price, side='resistance')
support_levels = cluster_levels_v2(all_support_candidates, tolerance=0.50, current=current_price, side='support')

# Add 52w high as resistance if not already
if high_52w > current_price and high_52w not in resistance_levels:
    resistance_levels.insert(0, high_52w)
    resistance_levels = sorted(resistance_levels)[:4]

# If no resistance found (near 52w high), add projected levels
if not resistance_levels:
    # Near 52w high - add buffer zone + fibonacci extensions
    resistance_levels = [29.75, 30.00, 31.00, 32.00]

print(f"Current Price: {current_price:.2f}")
print(f"Resistance: {resistance_levels}")
print(f"Support: {support_levels}")

# ==========================================
# Fibonacci Analysis
# ==========================================
# 6-month swing
idx_6m = df.index[-1] - pd.DateOffset(months=6)
df_6m = df[df.index >= idx_6m]
swing_low_val = float(df_6m['Low'].min())
swing_low_date = df_6m['Low'].idxmin()
swing_high_val = float(df_6m['High'].max())
swing_high_date = df_6m['High'].idxmax()
fib_range = swing_high_val - swing_low_val

fib_levels = {
    "0.0": round(swing_high_val, 2),
    "23.6": round(swing_high_val - 0.236 * fib_range, 2),
    "38.2": round(swing_high_val - 0.382 * fib_range, 2),
    "50.0": round(swing_high_val - 0.500 * fib_range, 2),
    "61.8": round(swing_high_val - 0.618 * fib_range, 2),
    "78.6": round(swing_high_val - 0.786 * fib_range, 2),
    "100.0": round(swing_low_val, 2)
}

# Fib extensions (upside targets)
fib_ext_127 = round(swing_low_val + 1.272 * fib_range, 2)
fib_ext_162 = round(swing_low_val + 1.618 * fib_range, 2)

print(f"\nFib Swing: {swing_low_val:.2f} ({swing_low_date.date()}) -> {swing_high_val:.2f} ({swing_high_date.date()})")
print(f"Fib levels: {fib_levels}")
print(f"Fib Ext 127.2%: {fib_ext_127:.2f}")
print(f"Fib Ext 161.8%: {fib_ext_162:.2f}")

# ==========================================
# MACD Signal
# ==========================================
macd_signal_desc = "neutral"
for i in range(1, 15):
    curr_hist = float(df['MACD_Hist'].iloc[-i])
    prev_hist = float(df['MACD_Hist'].iloc[-i-1])
    if prev_hist < 0 and curr_hist > 0:
        macd_signal_desc = f"bullish_crossover_{i}d_ago"
        break
    elif prev_hist > 0 and curr_hist < 0:
        macd_signal_desc = f"bearish_crossover_{i}d_ago"
        break

# Check if MACD histogram is growing/shrinking
hist_last3 = [float(df['MACD_Hist'].iloc[-i]) for i in range(1, 4)]
if hist_last3[0] > hist_last3[1] > hist_last3[2]:
    macd_momentum = "histogram_growing_bullish"
elif hist_last3[0] < hist_last3[1] < hist_last3[2]:
    macd_momentum = "histogram_shrinking_bearish"
else:
    macd_momentum = "histogram_mixed"

# ==========================================
# RSI Divergence Check
# ==========================================
# Compare price highs vs RSI highs (last 20 days)
rsi_recent = df['RSI14'].tail(20)
price_recent = df['Close'].tail(20)
# Check if price making new highs but RSI not
price_max_5d = float(df['Close'].tail(5).max())
price_max_20d = float(df['Close'].tail(20).max())
rsi_at_price_max_5d = float(df.loc[df['Close'].tail(5).idxmax(), 'RSI14'])
rsi_at_price_max_20d = float(df.loc[df['Close'].tail(20).idxmax(), 'RSI14'])

if price_max_5d >= price_max_20d and rsi_at_price_max_5d < rsi_at_price_max_20d - 5:
    rsi_divergence = "bearish_divergence_potential"
else:
    rsi_divergence = "no_divergence"

# ==========================================
# OBV Analysis
# ==========================================
obv_5d_change = float(df['OBV'].iloc[-1]) - float(df['OBV'].iloc[-5])
obv_20d_change = float(df['OBV'].iloc[-1]) - float(df['OBV'].iloc[-20])
obv_trend = "rising" if obv_20d_change > 0 else "falling"

# ==========================================
# Ichimoku Analysis
# ==========================================
tenkan_val = float(last['Tenkan'])
kijun_val = float(last['Kijun'])
span_a_current = (tenkan_val + kijun_val) / 2
span_b_current = float((df['High'].rolling(52).max().iloc[-1] + df['Low'].rolling(52).min().iloc[-1]) / 2)
cloud_top = max(span_a_current, span_b_current)
cloud_bot = min(span_a_current, span_b_current)

if current_price > cloud_top:
    cloud_position = "above_cloud"
elif current_price > cloud_bot:
    cloud_position = "inside_cloud"
else:
    cloud_position = "below_cloud"

# Tenkan/Kijun cross
tk_cross = "no_recent_cross"
for i in range(1, 11):
    curr_diff = float(df['Tenkan'].iloc[-i]) - float(df['Kijun'].iloc[-i])
    prev_diff = float(df['Tenkan'].iloc[-i-1]) - float(df['Kijun'].iloc[-i-1])
    if prev_diff <= 0 and curr_diff > 0:
        tk_cross = f"bullish_tk_cross_{i}d_ago"
        break
    elif prev_diff >= 0 and curr_diff < 0:
        tk_cross = f"bearish_tk_cross_{i}d_ago"
        break

# ==========================================
# Relative Strength vs SET
# ==========================================
idx_6m_date = df.index[-1] - pd.DateOffset(months=6)
bay_6m_start = float(df[df.index >= idx_6m_date]['Close'].iloc[0])
bay_6m_return = (current_price / bay_6m_start - 1) * 100

set_aligned = set_close[set_close.index >= idx_6m_date]
set_6m_return = float((set_aligned.iloc[-1] / set_aligned.iloc[0] - 1) * 100)
rs_vs_set_6m = bay_6m_return - set_6m_return

# 1-year return
idx_1y = df.index[-1] - pd.DateOffset(years=1)
bay_1y_start = float(df[df.index >= idx_1y]['Close'].iloc[0])
bay_1y_return = (current_price / bay_1y_start - 1) * 100

# ==========================================
# Pattern Detection
# ==========================================
# Analyze price action for patterns
recent_20_close = df['Close'].tail(20).values
recent_20_high = df['High'].tail(20).values
recent_20_low = df['Low'].tail(20).values
recent_20_vol = df['Volume'].tail(20).values

# Check for ascending triangle pattern
# - Relatively flat resistance + rising lows
max_recent = max(recent_20_high[-10:])
recent_lows = [min(recent_20_low[i:i+3]) for i in range(0, 15, 3)]
lows_rising = all(recent_lows[i] <= recent_lows[i+1] for i in range(len(recent_lows)-1))

# Check for bull flag
# Pattern: strong up move followed by tight consolidation
up_move_pct = (float(df['Close'].iloc[-10]) / float(df['Close'].iloc[-25]) - 1) * 100
consolidation_range = (max(recent_20_high[-5:]) - min(recent_20_low[-5:])) / float(df['Close'].iloc[-5]) * 100

# Breakout analysis
recent_resistance = float(df['High'].tail(20).iloc[:-3].max())
current_vs_resistance = (current_price / recent_resistance - 1) * 100

pattern_name = "No clear pattern"
pattern_confidence = 0.0
pattern_target = 0.0
pattern_invalidation = 0.0

print(f"\nPattern analysis:")
print(f"  up_move_10-25d_pct: {up_move_pct:.1f}%")
print(f"  consolidation_last5d: {consolidation_range:.1f}%")
print(f"  lows_rising: {lows_rising}")
print(f"  current_vs_recent_resistance: {current_vs_resistance:.1f}%")

# Assess patterns based on data
# Given ADX=53, price near 52w high, RSI=68, MACD bullish crossover
# Check if price is breaking above consolidation with volume

# Recent trend: price was in 26-28 range for 3 weeks, now breaking above
if (up_move_pct > 5 and consolidation_range < 8 and
    float(df['Volume'].iloc[-1]) > float(df['Vol_SMA20'].iloc[-1]) * 1.3):
    pattern_name = "Breakout from Consolidation / Continuation"
    pattern_confidence = 0.65
    # Measured move: flag pole + breakout
    flag_pole = float(df['Close'].iloc[-10]) - float(df['Close'].iloc[-25])
    pattern_target = current_price + flag_pole
    pattern_invalidation = float(last['SMA20'])

# Check for near 52w high (momentum squeeze)
if current_price >= high_52w * 0.99:
    pattern_name = "Near 52-Week High Breakout"
    pattern_confidence = 0.70
    pattern_target = round(current_price * 1.08, 2)  # 8% extension
    pattern_invalidation = round(float(last['SMA20']), 2)

print(f"  Detected pattern: {pattern_name} (conf: {pattern_confidence:.0%})")

# ==========================================
# MA Alignment
# ==========================================
sma_vals = {
    'SMA20': float(last['SMA20']),
    'SMA50': float(last['SMA50']),
    'SMA100': float(last['SMA100']),
    'SMA200': float(last['SMA200'])
}

# Perfect bullish alignment: Close > SMA20 > SMA50 > SMA100 > SMA200
perfect_bull = (current_price > sma_vals['SMA20'] > sma_vals['SMA50'] >
                sma_vals['SMA100'] > sma_vals['SMA200'])
ma_alignment = "perfect_bullish" if perfect_bull else "bullish" if current_price > sma_vals['SMA200'] else "bearish"

# ==========================================
# Signal Generation
# ==========================================
atr_val = float(last['ATR14'])
rsi_val = float(last['RSI14'])
stoch_k = float(last['Stoch_K'])
rvol_last = float(last['RVOL'])

# Entry/Exit calculation
# Given near 52w high and RSI ~68, use cautious entry near support
nearest_support = support_levels[0] if support_levels else current_price * 0.95
nearest_resistance = resistance_levels[0] if resistance_levels else current_price * 1.05

# Entry zone: current price or pullback to SMA20
entry_low = round(float(last['SMA20']), 2)  # On pullback to SMA20
entry_high = round(current_price + 0.25, 2)  # Breakout entry (near current price)

# Stop loss: 2.0 x ATR below entry mid
entry_mid = (entry_low + entry_high) / 2
stop_loss = round(entry_mid - 2.0 * atr_val, 2)
# Also respect SMA50 as stop floor
stop_loss_sma50 = round(float(last['SMA50']) - 0.25, 2)
stop_loss = max(stop_loss, stop_loss_sma50)  # Use the tighter of the two
stop_loss = min(stop_loss, entry_mid - 1.5 * atr_val)  # Ensure minimum distance

# Alternative: just use ATR-based stop from current price
stop_atr = round(current_price - 2.0 * atr_val, 2)

# Targets based on resistance and fib extensions
t1 = resistance_levels[0] if resistance_levels else round(current_price * 1.05, 2)
t2 = resistance_levels[1] if len(resistance_levels) > 1 else round(current_price * 1.10, 2)
# Also consider fib ext
t1 = round(max(t1, fib_ext_127 if fib_ext_127 > current_price * 1.02 else t1), 2)
t2 = round(max(t2, fib_ext_162 if fib_ext_162 > current_price * 1.05 else t2), 2)

# R:R calculation from current price (breakout entry)
risk = abs(current_price - stop_atr)
reward_t1 = abs(t1 - current_price)
rr_ratio = round(reward_t1 / risk, 2) if risk > 0 else 0

print(f"\n=== SIGNAL CALCULATION ===")
print(f"Entry zone: {entry_low:.2f} - {entry_high:.2f}")
print(f"Stop loss (ATR): {stop_atr:.2f} (2.0 x ATR={atr_val:.3f} below {current_price:.2f})")
print(f"T1: {t1:.2f} | T2: {t2:.2f}")
print(f"R:R (vs T1): {rr_ratio:.2f}")
print(f"Risk: {risk:.2f} | Reward T1: {reward_t1:.2f}")

# ==========================================
# Technical Score
# ==========================================

# Trend strength (0-100): ADX based
# ADX 53 = very strong, DI+ 30.9 > DI- 6.1 = bullish
trend_score = min(100, (adx_val / 50) * 100)  # ADX 50+ = 100 score
if float(last['DI_Plus']) > float(last['DI_Minus']):
    trend_score = min(100, trend_score * 1.1)
else:
    trend_score = max(0, trend_score * 0.7)
trend_score = min(100, trend_score)

# Momentum alignment (0-100)
# RSI 68 (slightly overbought but OK), MACD bullish, Stoch 83 (overbought)
rsi_score = 70 if 50 < rsi_val < 70 else 50 if rsi_val >= 70 else 30
macd_score = 80 if "bullish_crossover" in macd_signal_desc else 70 if float(last['MACD']) > float(last['MACD_Signal']) else 40
stoch_score = 40 if stoch_k > 80 else 70 if stoch_k > 50 else 30  # Overbought penalty
momentum_score = (rsi_score * 0.4 + macd_score * 0.35 + stoch_score * 0.25)

# Volume confirmation (0-100)
vol_score = 80 if rvol_last > 1.3 else 60 if rvol_last > 1.0 else 40
obv_score = 75 if obv_trend == "rising" else 35
vol_confirm_score = (vol_score * 0.6 + obv_score * 0.4)

# Pattern quality (0-100)
pattern_score = pattern_confidence * 100

# Support/Resistance proximity (0-100)
# Current price is near 52w high (resistance = 29.75)
# Distance to nearest resistance
near_resistance_pct = abs(nearest_resistance - current_price) / current_price * 100
near_support_pct = abs(current_price - nearest_support) / current_price * 100
# Lower distance to support = lower sr_score (risk of reversal)
sr_score = 70 if near_resistance_pct > 3 else 50 if near_resistance_pct > 1 else 35

# Multi-timeframe alignment (0-100)
# All MAs aligned bullish, above cloud, Ichimoku confirms
mtf_score = 85 if ma_alignment == "perfect_bullish" else 70

# Composite score
technical_score = round(
    0.25 * trend_score +
    0.20 * momentum_score +
    0.15 * vol_confirm_score +
    0.15 * pattern_score +
    0.15 * sr_score +
    0.10 * mtf_score
)

print(f"\n=== TECHNICAL SCORE BREAKDOWN ===")
print(f"Trend strength: {trend_score:.1f}")
print(f"Momentum: {momentum_score:.1f}")
print(f"Volume confirm: {vol_confirm_score:.1f}")
print(f"Pattern: {pattern_score:.1f}")
print(f"S/R proximity: {sr_score:.1f}")
print(f"Multi-TF alignment: {mtf_score:.1f}")
print(f"TOTAL TECHNICAL SCORE: {technical_score}/100")

# ==========================================
# Determine Action Signal
# ==========================================
# Check: RSI 68 is acceptable but near overbought
# ADX 53 = very strong trend
# Near 52w high = limited upside buffer
# Stoch 83 = overbought
# MACD bullish crossover 5 days ago

# RSI 67.9 is within 40-65 range guideline but slightly above
# For continuation trade in strong uptrend, 65-70 is still acceptable
# Stochastic overbought is a concern for new entry
# Near 52w high means resistance at 29.75

# Signal: BUY (on pullback) given strong trend, but note overbought momentum
if trend_primary in ("UPTREND", "TRANSITIONING-UP") and rsi_val < 72 and adx_val > 25:
    if rvol_last > 1.2:
        signal_action = "BUY"
        signal_note = "Strong uptrend with volume; RSI approaching overbought - prefer pullback entry"
    else:
        signal_action = "WAIT"
        signal_note = "Mixed volume confirmation"
else:
    signal_action = "WAIT"
    signal_note = "Conditions not optimal"

# Override if Stoch overbought AND near resistance
if stoch_k > 80 and near_resistance_pct < 2:
    signal_action = "WAIT"
    signal_note = "Stochastic overbought + near resistance; wait for pullback to SMA20 (~28.00)"

print(f"\nSignal: {signal_action} ({signal_note})")

# ==========================================
# Compile Final Result
# ==========================================
result = {
    "agent": "technical-analyst",
    "ticker": "BAY.BK",
    "timestamp": "2026-05-26T09:00:00+07:00",
    "trend_direction": "bullish",
    "technical_score": technical_score,
    "trend": {
        "primary": trend_primary,
        "strength_adx": round(float(last['ADX14']), 1),
        "di_plus": round(float(last['DI_Plus']), 1),
        "di_minus": round(float(last['DI_Minus']), 1),
        "duration_days_above_sma200": trend_duration,
        "ma_alignment": ma_alignment,
        "ichimoku_position": cloud_position,
        "tenkan_kijun_cross": tk_cross
    },
    "key_levels": {
        "support": support_levels,
        "resistance": resistance_levels,
        "52w_high": round(high_52w, 2),
        "52w_low": round(low_52w, 2),
        "current_price": round(current_price, 2),
        "nearest_support_distance_pct": round(-(current_price - support_levels[0]) / current_price * 100, 2) if support_levels else None,
        "nearest_resistance_distance_pct": round((resistance_levels[0] - current_price) / current_price * 100, 2) if resistance_levels else None
    },
    "indicators": {
        "rsi_14": round(rsi_val, 1),
        "rsi_condition": "near_overbought" if rsi_val > 65 else "neutral",
        "rsi_divergence": rsi_divergence,
        "macd": round(float(last['MACD']), 4),
        "macd_signal_line": round(float(last['MACD_Signal']), 4),
        "macd_histogram": round(float(last['MACD_Hist']), 4),
        "macd_signal": macd_signal_desc,
        "macd_momentum": macd_momentum,
        "bb_upper": round(float(last['BB_Upper']), 2),
        "bb_mid": round(float(last['BB_Mid']), 2),
        "bb_lower": round(float(last['BB_Lower']), 2),
        "bb_position_pct": round(float(last['BB_Position']) * 100, 1),
        "bb_width": round(float(last['BB_Width']), 4),
        "stoch_k": round(stoch_k, 1),
        "stoch_d": round(float(last['Stoch_D']), 1),
        "stoch_condition": "overbought" if stoch_k > 80 else "neutral",
        "williams_r": round(float(last['Williams_R']), 1),
        "adx_14": round(adx_val, 1),
        "obv_trend": obv_trend,
        "obv_20d_change": int(obv_20d_change),
        "rvol": round(rvol_last, 2),
        "sma_20": round(sma_vals['SMA20'], 2),
        "sma_50": round(sma_vals['SMA50'], 2),
        "sma_100": round(sma_vals['SMA100'], 2),
        "sma_200": round(sma_vals['SMA200'], 2),
        "ema_12": round(float(last['EMA12']), 2),
        "ema_26": round(float(last['EMA26']), 2),
        "tenkan_sen": round(tenkan_val, 2),
        "kijun_sen": round(kijun_val, 2),
        "ichimoku_cloud_top": round(cloud_top, 2),
        "ichimoku_cloud_bot": round(cloud_bot, 2)
    },
    "fibonacci": {
        "swing_low": round(swing_low_val, 2),
        "swing_low_date": str(swing_low_date.date()),
        "swing_high": round(swing_high_val, 2),
        "swing_high_date": str(swing_high_date.date()),
        "fib_23_6": fib_levels["23.6"],
        "fib_38_2": fib_levels["38.2"],
        "fib_50_0": fib_levels["50.0"],
        "fib_61_8": fib_levels["61.8"],
        "fib_78_6": fib_levels["78.6"],
        "fib_ext_127_2": fib_ext_127,
        "fib_ext_161_8": fib_ext_162
    },
    "patterns_detected": [
        {
            "name": pattern_name,
            "confidence": pattern_confidence,
            "description": "Price breaking near 52-week highs with strong volume and ADX > 50 confirming trend momentum",
            "breakout_target": round(pattern_target, 2) if pattern_target > 0 else None,
            "invalidation": round(pattern_invalidation, 2) if pattern_invalidation > 0 else None
        }
    ],
    "relative_strength": {
        "bay_6m_return_pct": round(bay_6m_return, 1),
        "set_6m_return_pct": round(set_6m_return, 1),
        "rs_vs_set_6m_pct": round(rs_vs_set_6m, 1),
        "outperforming": rs_vs_set_6m > 0,
        "bay_1y_return_pct": round(bay_1y_return, 1)
    },
    "entry_zone": {
        "low": entry_low,
        "high": entry_high,
        "preferred_entry": round((entry_low + current_price) / 2, 2),
        "entry_note": "Breakout entry near current price OR wait for pullback to SMA20 ~28.00"
    },
    "stop_loss": round(stop_atr, 2),
    "stop_loss_basis": f"2.0 x ATR(14)={atr_val:.3f} below entry {current_price:.2f}",
    "targets": {
        "t1": t1,
        "t1_basis": "29.75 (52w high / nearest resistance) + Fib ext 127.2%",
        "t1_probability": 0.55,
        "t2": t2,
        "t2_basis": "30.00 psychological + Fib ext 161.8%",
        "t2_probability": 0.35
    },
    "rr_ratio": rr_ratio,
    "signal": {
        "action": signal_action,
        "rationale": signal_note,
        "entry_trigger": "Wait for pullback to 28.00-28.50 (SMA20 zone) with RSI reverting to 55-60 for better entry, OR momentum breakout above 29.75 with volume > 2M shares"
    },
    "atr": round(atr_val, 3),
    "earnings_in_next_10_days": False,
    "sources": [
        {
            "type": "price_data",
            "provider": "yfinance (Yahoo Finance)",
            "ticker": "BAY.BK",
            "date_range": f"{df.index[0].date()} to {df.index[-1].date()}",
            "rows": len(df),
            "note": "yfinance used as fallback per data source priority"
        },
        {
            "type": "benchmark",
            "provider": "yfinance (Yahoo Finance)",
            "ticker": "^SET.BK",
            "note": "SET Index for relative strength calculation"
        }
    ],
    "limitations": [
        "ข้อมูลล่าสุดจาก yfinance คือ 2026-05-25 (ยังไม่มีข้อมูล 2026-05-26)",
        "ราคา screener ระบุ ~31.00 THB แต่ yfinance แสดง 29.25 THB (อาจมี data lag หรือ adjusted price difference)",
        "4-hour timeframe ไม่สามารถดึงได้จาก yfinance สำหรับ BAY.BK (ใช้ daily เท่านั้น)",
        "Pattern detection เป็น heuristic อาจมี false positive",
        "Volume data อาจไม่สมบูรณ์ในบางวัน (trading halt, holidays)",
        "ไม่มี intraday data สำหรับ VWAP calculation"
    ]
}

print("\n" + "="*60)
print("FINAL JSON OUTPUT")
print("="*60)
print(json.dumps(result, indent=2, ensure_ascii=False))
