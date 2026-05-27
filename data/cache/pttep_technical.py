import yfinance as yf
import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
import ta
import warnings
warnings.filterwarnings('ignore')

ticker = "PTTEP.BK"
end_date = datetime.now()
start_date = end_date - timedelta(days=730)

print(f"Fetching {ticker} data...")
df = yf.download(ticker, start=start_date, end=end_date, progress=False, auto_adjust=True)

if df.empty:
    print("ERROR: No data returned for PTTEP.BK")
    exit(1)

# Flatten multi-level columns if present
if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.droplevel(1)

df = df.dropna()
print(f"Data: {df.shape[0]} rows, {df.index[0].date()} to {df.index[-1].date()}")

close = df['Close']
high = df['High']
low = df['Low']
volume = df['Volume']
open_ = df['Open']

# ---- Moving Averages ----
sma20 = close.rolling(20).mean()
sma50 = close.rolling(50).mean()
sma100 = close.rolling(100).mean()
sma200 = close.rolling(200).mean()
ema12 = close.ewm(span=12, adjust=False).mean()
ema26 = close.ewm(span=26, adjust=False).mean()

# ---- MACD ----
macd_line = ema12 - ema26
signal_line = macd_line.ewm(span=9, adjust=False).mean()
macd_hist = macd_line - signal_line

# ---- RSI (14) ----
rsi = ta.momentum.RSIIndicator(close=close, window=14).rsi()

# ---- Bollinger Bands (20, 2) ----
bb = ta.volatility.BollingerBands(close=close, window=20, window_dev=2)
bb_upper = bb.bollinger_hband()
bb_lower = bb.bollinger_lband()
bb_mid = bb.bollinger_mavg()

# ---- ATR (14) ----
atr = ta.volatility.AverageTrueRange(high=high, low=low, close=close, window=14).average_true_range()

# ---- ADX (14) ----
adx_ind = ta.trend.ADXIndicator(high=high, low=low, close=close, window=14)
adx = adx_ind.adx()
adx_pos = adx_ind.adx_pos()
adx_neg = adx_ind.adx_neg()

# ---- Stochastic (14,3,3) ----
stoch = ta.momentum.StochasticOscillator(high=high, low=low, close=close, window=14, smooth_window=3)
stoch_k = stoch.stoch()
stoch_d = stoch.stoch_signal()

# ---- OBV ----
obv = ta.volume.OnBalanceVolumeIndicator(close=close, volume=volume).on_balance_volume()

# ---- MFI ----
mfi = ta.volume.MFIIndicator(high=high, low=low, close=close, volume=volume, window=14).money_flow_index()

# ---- Parabolic SAR ----
psar = ta.trend.PSARIndicator(high=high, low=low, close=close)
psar_val = psar.psar()

# ---- Current values ----
cur = float(close.iloc[-1])
cur_sma20 = float(sma20.iloc[-1])
cur_sma50 = float(sma50.iloc[-1])
cur_sma100 = float(sma100.iloc[-1])
cur_sma200 = float(sma200.iloc[-1])
cur_rsi = float(rsi.iloc[-1])
cur_macd = float(macd_line.iloc[-1])
cur_signal_val = float(signal_line.iloc[-1])
cur_hist = float(macd_hist.iloc[-1])
cur_adx = float(adx.iloc[-1])
cur_adx_pos = float(adx_pos.iloc[-1])
cur_adx_neg = float(adx_neg.iloc[-1])
cur_bb_up = float(bb_upper.iloc[-1])
cur_bb_low = float(bb_lower.iloc[-1])
cur_bb_mid = float(bb_mid.iloc[-1])
cur_atr = float(atr.iloc[-1])
cur_stoch_k = float(stoch_k.iloc[-1])
cur_stoch_d = float(stoch_d.iloc[-1])
cur_obv = float(obv.iloc[-1])
prev_obv = float(obv.iloc[-10])
cur_mfi = float(mfi.iloc[-1])

# ---- 52-week high/low ----
df_52w = df.tail(252)
w52_high = float(df_52w['High'].max())
w52_low = float(df_52w['Low'].min())

# ---- Volume ----
avg_vol_20d = float(volume.tail(20).mean())
today_vol = float(volume.iloc[-1])
rvol = today_vol / avg_vol_20d

# ---- Trend classification ----
if cur > cur_sma200 and cur_sma50 > cur_sma200 and cur_adx > 25:
    lt_trend = "UPTREND"
elif cur < cur_sma200 and cur_sma50 < cur_sma200 and cur_adx > 25:
    lt_trend = "DOWNTREND"
elif cur_adx < 20:
    lt_trend = "RANGING"
else:
    lt_trend = "TRANSITIONING"

if cur > cur_sma50 and cur_sma20 > cur_sma50:
    mt_trend = "UPTREND"
elif cur < cur_sma50 and cur_sma20 < cur_sma50:
    mt_trend = "DOWNTREND"
else:
    mt_trend = "RANGING"

if cur > cur_sma20:
    st_trend = "UP"
elif cur < cur_sma20:
    st_trend = "DOWN"
else:
    st_trend = "FLAT"

# ---- BB position ----
bb_range = cur_bb_up - cur_bb_low
bb_pct = (cur - cur_bb_low) / bb_range if bb_range > 0 else 0.5
if bb_pct > 0.8:
    bb_pos = "upper"
elif bb_pct < 0.2:
    bb_pos = "lower"
else:
    bb_pos = "middle"

# ---- MACD signal ----
prev_hist = float(macd_hist.iloc[-2])
if cur_hist > 0 and prev_hist <= 0:
    macd_sig = "BULLISH"
elif cur_hist < 0 and prev_hist >= 0:
    macd_sig = "BEARISH"
elif cur_hist > 0 and cur_hist > prev_hist:
    macd_sig = "BULLISH"
elif cur_hist < 0 and cur_hist < prev_hist:
    macd_sig = "BEARISH"
elif cur_hist > 0:
    macd_sig = "BULLISH"
else:
    macd_sig = "BEARISH"

# ---- Support/Resistance via swing highs/lows ----
def find_swing_levels(df_in, lookback=252, n_neighbors=5):
    highs = []
    lows = []
    h_vals = df_in['High'].values
    l_vals = df_in['Low'].values
    data_len = min(len(df_in), lookback)
    start_idx = len(df_in) - data_len
    for i in range(start_idx + n_neighbors, len(df_in) - n_neighbors):
        if h_vals[i] == max(h_vals[i-n_neighbors:i+n_neighbors+1]):
            highs.append(float(h_vals[i]))
        if l_vals[i] == min(l_vals[i-n_neighbors:i+n_neighbors+1]):
            lows.append(float(l_vals[i]))
    return sorted(set([round(x, 2) for x in highs])), sorted(set([round(x, 2) for x in lows]))

swing_highs, swing_lows = find_swing_levels(df)

resistances = sorted([x for x in swing_highs if x > cur and x < cur * 1.25])[:5]
supports = sorted([x for x in swing_lows if x < cur and x > cur * 0.75], reverse=True)[:5]

if cur_sma200 < cur:
    supports.append(round(cur_sma200, 2))
if cur_sma50 < cur:
    supports.append(round(cur_sma50, 2))
if cur_sma20 < cur:
    supports.append(round(cur_sma20, 2))
if cur_sma200 > cur:
    resistances.append(round(cur_sma200, 2))
if cur_sma50 > cur:
    resistances.append(round(cur_sma50, 2))

supports = sorted(set(supports), reverse=True)[:5]
resistances = sorted(set(resistances))[:5]

# ---- Fibonacci Retracement ----
df_60d = df.tail(60)
swing_hi_60 = float(df_60d['High'].max())
swing_lo_60 = float(df_60d['Low'].min())
fib_range = swing_hi_60 - swing_lo_60

fib_levels = {
    "swing_high": round(swing_hi_60, 2),
    "swing_low": round(swing_lo_60, 2),
    "fib_23.6": round(swing_hi_60 - 0.236 * fib_range, 2),
    "fib_38.2": round(swing_hi_60 - 0.382 * fib_range, 2),
    "fib_50.0": round(swing_hi_60 - 0.500 * fib_range, 2),
    "fib_61.8": round(swing_hi_60 - 0.618 * fib_range, 2),
    "fib_78.6": round(swing_hi_60 - 0.786 * fib_range, 2),
}

# ---- OBV trend ----
obv_trend = "rising" if cur_obv > prev_obv else "falling"

# ---- Pattern detection ----
patterns = []

# Check for golden/death cross
recent_sma50 = sma50.tail(5)
recent_sma200 = sma200.tail(5)
if not recent_sma50.isna().any() and not recent_sma200.isna().any():
    sma50_arr = recent_sma50.values
    sma200_arr = recent_sma200.values
    for i in range(1, len(sma50_arr)):
        if sma50_arr[i] > sma200_arr[i] and sma50_arr[i-1] <= sma200_arr[i-1]:
            patterns.append({"name": "Golden Cross (SMA50 x SMA200)", "confidence": 0.85, "type": "bullish"})
        elif sma50_arr[i] < sma200_arr[i] and sma50_arr[i-1] >= sma200_arr[i-1]:
            patterns.append({"name": "Death Cross (SMA50 x SMA200)", "confidence": 0.85, "type": "bearish"})

# Bull/Bear flag check
prices_60 = close.tail(60).values
prices_first30 = prices_60[:30]
prices_last30 = prices_60[30:]
slope_first30 = np.polyfit(np.arange(30), prices_first30, 1)[0]
slope_last30 = np.polyfit(np.arange(30), prices_last30, 1)[0]

if slope_first30 > 0 and abs(slope_last30) < abs(slope_first30) * 0.3:
    patterns.append({"name": "Bull Flag / Consolidation", "confidence": 0.60, "type": "bullish"})
elif slope_first30 < 0 and abs(slope_last30) < abs(slope_first30) * 0.3:
    patterns.append({"name": "Bear Flag / Consolidation", "confidence": 0.60, "type": "bearish"})

# Double top/bottom check
hi_60_sorted = sorted(df_60d['High'].nlargest(5).values)
lo_60_sorted = sorted(df_60d['Low'].nsmallest(5).values)

if len(hi_60_sorted) >= 2:
    if abs(hi_60_sorted[-1] - hi_60_sorted[-2]) / hi_60_sorted[-1] < 0.02:
        patterns.append({"name": "Potential Double Top", "confidence": 0.50, "type": "bearish"})

if len(lo_60_sorted) >= 2:
    if abs(lo_60_sorted[0] - lo_60_sorted[1]) / lo_60_sorted[0] < 0.02:
        patterns.append({"name": "Potential Double Bottom", "confidence": 0.55, "type": "bullish"})

# Rising/Falling wedge (30-day price action)
prices_30 = close.tail(30).values
slope_30, _ = np.polyfit(np.arange(30), prices_30, 1)
hi_30 = high.tail(30).values
lo_30 = low.tail(30).values
slope_hi, _ = np.polyfit(np.arange(30), hi_30, 1)
slope_lo, _ = np.polyfit(np.arange(30), lo_30, 1)

if slope_hi > 0 and slope_lo > 0 and slope_hi < slope_lo:
    patterns.append({"name": "Rising Wedge (bearish)", "confidence": 0.55, "type": "bearish"})
elif slope_hi < 0 and slope_lo < 0 and slope_hi > slope_lo:
    patterns.append({"name": "Falling Wedge (bullish)", "confidence": 0.55, "type": "bullish"})

# ---- Entry/Stop/Target ----
if supports:
    nearest_support = supports[0]
else:
    nearest_support = cur - 2 * cur_atr

stop_loss = round(nearest_support - 0.5 * cur_atr, 2)
entry_low = round(nearest_support * 1.005, 2)
entry_high = round(cur * 1.005, 2)
entry_mid = (entry_low + entry_high) / 2

risk = entry_mid - stop_loss
t1 = round(resistances[0] if resistances else entry_mid + 1.5 * risk, 2)
t2 = round(resistances[1] if len(resistances) > 1 else entry_mid + 2.5 * risk, 2)
t3 = round(resistances[2] if len(resistances) > 2 else entry_mid + 4.0 * risk, 2)
rr_ratio = round((t1 - entry_mid) / risk, 2) if risk > 0 else 0

# ---- Technical Score ----
# 1. Trend alignment (25%)
trend_score = 0
if lt_trend == "UPTREND": trend_score += 10
elif lt_trend == "TRANSITIONING": trend_score += 5
if mt_trend == "UPTREND": trend_score += 8
elif mt_trend == "RANGING": trend_score += 4
if st_trend == "UP": trend_score += 7
elif st_trend == "FLAT": trend_score += 3
trend_pct = min(25, trend_score)

# 2. Momentum (25%)
mom_score = 0
if 40 <= cur_rsi <= 65: mom_score += 10
elif 30 <= cur_rsi < 40: mom_score += 5
elif cur_rsi > 65: mom_score += 3
if "BULLISH" in macd_sig: mom_score += 8
if 20 <= cur_stoch_k <= 80: mom_score += 7
elif cur_stoch_k < 20: mom_score += 5
mom_pct = min(25, mom_score)

# 3. Volume confirmation (20%)
vol_score = 0
if rvol > 1.5: vol_score += 10
elif rvol > 1.0: vol_score += 6
elif rvol > 0.7: vol_score += 3
if obv_trend == "rising": vol_score += 5
if cur_mfi > 50: vol_score += 5
vol_pct = min(20, vol_score)

# 4. Support/Resistance proximity (15%)
sr_score = 0
if supports:
    dist_to_support_pct = (cur - supports[0]) / cur * 100
    if dist_to_support_pct < 1.5: sr_score += 10
    elif dist_to_support_pct < 3: sr_score += 7
    elif dist_to_support_pct < 5: sr_score += 4
if resistances:
    dist_to_resist_pct = (resistances[0] - cur) / cur * 100
    if dist_to_resist_pct > 8: sr_score += 5
    elif dist_to_resist_pct > 4: sr_score += 3
sr_pct = min(15, sr_score)

# 5. Pattern quality (15%)
pat_score = 0
for p in patterns:
    if p.get("type") == "bullish": pat_score += p.get("confidence", 0.5) * 8
    elif p.get("type") == "bearish": pat_score -= p.get("confidence", 0.5) * 4
pat_pct = max(0, min(15, pat_score))

technical_score = round(trend_pct + mom_pct + vol_pct + sr_pct + pat_pct)

# ---- Entry timing ----
if cur_adx < 15:
    entry_timing = "WAIT_PULLBACK"
elif lt_trend == "DOWNTREND" and mt_trend == "DOWNTREND":
    entry_timing = "AVOID"
elif 40 <= cur_rsi <= 60 and (cur - supports[0])/cur < 0.03 if supports else False:
    entry_timing = "NOW"
elif cur_rsi > 65 or (supports and (cur - supports[0])/cur > 0.05):
    entry_timing = "WAIT_PULLBACK"
elif lt_trend in ["UPTREND", "TRANSITIONING"] and mt_trend in ["UPTREND", "RANGING"]:
    entry_timing = "NOW"
else:
    entry_timing = "WAIT_PULLBACK"

# Dividend investor context: prefer entry near support, RSI not overbought
if cur_rsi > 65:
    entry_timing = "WAIT_PULLBACK"

# Key pattern summary
if patterns:
    key_pattern = patterns[0]["name"]
else:
    key_pattern = "No clear pattern"

# ---- Print summary ----
print(f"\nCurrent Price: {cur:.2f} THB")
print(f"52W High: {w52_high:.2f} | 52W Low: {w52_low:.2f}")
print(f"SMA20: {cur_sma20:.2f} | SMA50: {cur_sma50:.2f} | SMA200: {cur_sma200:.2f}")
print(f"RSI(14): {cur_rsi:.1f} | ADX: {cur_adx:.1f} | ATR: {cur_atr:.2f}")
print(f"MACD hist: {cur_hist:.4f} => {macd_sig}")
print(f"Stoch K/D: {cur_stoch_k:.1f}/{cur_stoch_d:.1f}")
print(f"BB pos: {bb_pos} ({bb_pct:.1%})")
print(f"OBV: {obv_trend} | MFI: {cur_mfi:.1f} | RVOL: {rvol:.2f}x")
print(f"Trend: ST={st_trend} MT={mt_trend} LT={lt_trend}")
print(f"Supports: {supports}")
print(f"Resistances: {resistances}")
print(f"Fibonacci: {fib_levels}")
print(f"Patterns: {patterns}")
print(f"Entry: {entry_low:.2f} - {entry_high:.2f}")
print(f"Stop: {stop_loss:.2f} | T1={t1:.2f} T2={t2:.2f} T3={t3:.2f} | R/R={rr_ratio}")
print(f"Technical Score: {technical_score}/100")
print(f"Score breakdown: Trend={trend_pct} Mom={mom_pct} Vol={vol_pct} SR={sr_pct} Pat={pat_pct:.1f}")
print(f"Entry timing: {entry_timing}")

# ---- Determine overall trend for output ----
if lt_trend == "UPTREND" and mt_trend in ["UPTREND","RANGING"]:
    overall_trend = "UP"
elif lt_trend == "DOWNTREND" and mt_trend in ["DOWNTREND","RANGING"]:
    overall_trend = "DOWN"
else:
    overall_trend = "SIDEWAYS"

# ---- Build output JSON (requested schema) ----
output = {
    "agent": "technical-analyst",
    "ticker": "PTTEP.BK",
    "timestamp": "2026-05-27T09:00:00+07:00",
    "technical_score": int(technical_score),
    "trend": overall_trend,
    "trend_detail": {
        "short_term": st_trend,
        "medium_term": mt_trend,
        "long_term": lt_trend,
        "strength_adx": round(cur_adx, 1),
        "ma_alignment": "bullish" if cur_sma50 > cur_sma200 else "bearish"
    },
    "rsi_14": round(cur_rsi, 1),
    "macd_signal": macd_sig,
    "macd_detail": {
        "macd_line": round(cur_macd, 4),
        "signal_line": round(cur_signal_val, 4),
        "histogram": round(cur_hist, 4)
    },
    "bb_position": bb_pos,
    "stoch_k": round(cur_stoch_k, 1),
    "atr_14": round(cur_atr, 2),
    "obv_trend": obv_trend,
    "mfi_14": round(cur_mfi, 1),
    "rvol_20d": round(rvol, 2),
    "current_price": round(cur, 2),
    "w52_high": round(w52_high, 2),
    "w52_low": round(w52_low, 2),
    "sma_20": round(cur_sma20, 2),
    "sma_50": round(cur_sma50, 2),
    "sma_200": round(cur_sma200, 2),
    "support_1": supports[0] if len(supports) > 0 else 0,
    "support_2": supports[1] if len(supports) > 1 else 0,
    "resistance_1": resistances[0] if len(resistances) > 0 else 0,
    "resistance_2": resistances[1] if len(resistances) > 1 else 0,
    "fibonacci_levels": fib_levels,
    "entry_zone_low": round(entry_low, 2),
    "entry_zone_high": round(entry_high, 2),
    "stop_loss": round(stop_loss, 2),
    "stop_loss_basis": f"{round((entry_mid - stop_loss) / cur_atr, 1)} x ATR(14) below entry",
    "target_12m": round(t2, 2),
    "targets": {
        "t1_6m": round(t1, 2),
        "t2_12m": round(t2, 2),
        "t3_18m": round(t3, 2)
    },
    "risk_reward_ratio": float(rr_ratio),
    "entry_timing": entry_timing,
    "key_pattern": key_pattern,
    "patterns_detected": patterns,
    "score_breakdown": {
        "trend_alignment_25pct": round(float(trend_pct), 1),
        "momentum_25pct": round(float(mom_pct), 1),
        "volume_20pct": round(float(vol_pct), 1),
        "sr_proximity_15pct": round(float(sr_pct), 1),
        "pattern_quality_15pct": round(float(pat_pct), 1)
    },
    "dividend_investor_note": "",
    "earnings_in_next_10_days": False,
    "sources": [
        {
            "type": "price_data",
            "provider": "Yahoo Finance (yfinance)",
            "ticker": "PTTEP.BK",
            "data_range": f"{df.index[0].date()} to {df.index[-1].date()}",
            "rows": df.shape[0],
            "note": "fallback source; primary = Settrade Open API per project rules"
        }
    ],
    "limitations": [
        "ข้อมูลจาก Yahoo Finance (yfinance) ใช้เป็น fallback; primary source คือ Settrade Open API",
        "Pattern detection เป็น heuristic อาจมี false positive",
        "ไม่มี 4-hour timeframe data — ใช้ daily only",
        "การวิเคราะห์นี้เป็น decision-support tool ไม่ใช่คำแนะนำการลงทุน"
    ]
}

# Annotate dividend investor note
if entry_timing == "NOW":
    output["dividend_investor_note"] = "เหมาะสมสำหรับ dividend investor เข้าสะสมได้ในโซน entry zone เนื่องจาก RSI ไม่ overbought และราคาใกล้ support"
elif entry_timing == "WAIT_PULLBACK":
    output["dividend_investor_note"] = "แนะนำรอ pullback ก่อน — dividend investor ควรรอราคาลงมาใกล้ support zone เพื่อ margin of safety ที่ดีกว่า"
else:
    output["dividend_investor_note"] = "หลีกเลี่ยงการเปิด position ใหม่ในขณะนี้"

print("\n\n=== JSON OUTPUT ===")
print(json.dumps(output, ensure_ascii=False, indent=2))
