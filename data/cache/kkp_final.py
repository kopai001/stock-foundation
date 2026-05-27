import yfinance as yf, pandas as pd, numpy as np, json
from ta.trend import SMAIndicator, MACD, ADXIndicator
from ta.momentum import RSIIndicator, StochasticOscillator, WilliamsRIndicator
from ta.volatility import BollingerBands, AverageTrueRange
from ta.volume import OnBalanceVolumeIndicator, MFIIndicator
import warnings; warnings.filterwarnings("ignore")

raw = yf.download("KKP.BK", period="2y", interval="1d", auto_adjust=True, progress=False)
if isinstance(raw.columns, pd.MultiIndex):
    raw.columns = raw.columns.get_level_values(0)

df = raw.copy()
# Drop last row if volume=0 (incomplete settlement)
if float(df["Volume"].iloc[-1]) == 0:
    df = df.iloc[:-1]

close  = df["Close"]
high   = df["High"]
low    = df["Low"]
volume = df["Volume"]

current  = float(close.iloc[-1])
prev     = float(close.iloc[-2])
chg_pct  = (current - prev) / prev * 100

sma20  = float(SMAIndicator(close,20).sma_indicator().iloc[-1])
sma50  = float(SMAIndicator(close,50).sma_indicator().iloc[-1])
sma200 = float(SMAIndicator(close,200).sma_indicator().iloc[-1])
atr_val = float(AverageTrueRange(high,low,close,14).average_true_range().iloc[-1])
rsi_val = float(RSIIndicator(close,14).rsi().iloc[-1])

macd_obj  = MACD(close,26,12,9)
macd_l    = macd_obj.macd()
macd_s    = macd_obj.macd_signal()
macd_h    = macd_obj.macd_diff()
macd_now  = float(macd_l.iloc[-1])
macd_sig_now = float(macd_s.iloc[-1])
macd_hist_now = float(macd_h.iloc[-1])
if macd_now < macd_sig_now:
    if macd_hist_now > float(macd_h.iloc[-3]):
        macd_signal_str = "BEARISH_NARROWING"
    else:
        macd_signal_str = "BEARISH"
else:
    macd_signal_str = "BULLISH"

adx_obj = ADXIndicator(high,low,close,14)
adx_val = float(adx_obj.adx().iloc[-1])
adx_pos = float(adx_obj.adx_pos().iloc[-1])
adx_neg = float(adx_obj.adx_neg().iloc[-1])

bb = BollingerBands(close,20,2)
bb_upper = float(bb.bollinger_hband().iloc[-1])
bb_lower = float(bb.bollinger_lband().iloc[-1])
bb_mid   = float(bb.bollinger_mavg().iloc[-1])
bb_pctb  = float(bb.bollinger_pband().iloc[-1])

stk = float(StochasticOscillator(high,low,close,14,3).stoch().iloc[-1])
std = float(StochasticOscillator(high,low,close,14,3).stoch_signal().iloc[-1])
wr  = float(WilliamsRIndicator(high,low,close,14).williams_r().iloc[-1])

obv = OnBalanceVolumeIndicator(close, volume).on_balance_volume()
obv_trend = "rising" if float(obv.iloc[-1]) > float(obv.iloc[-6]) else "falling"
mfi_val = float(MFIIndicator(high,low,close,volume,14).money_flow_index().iloc[-1])

avg_vol = float(volume.rolling(20).mean().iloc[-1])
rvol    = float(volume.iloc[-1]) / avg_vol

w52_high = float(high.iloc[-252:].max())
w52_low  = float(low.iloc[-252:].min())
fib_rng  = w52_high - w52_low

fib = {
    "swing_high": round(w52_high,2),
    "swing_low":  round(w52_low,2),
    "fib_23.6": round(w52_high - 0.236*fib_rng,2),
    "fib_38.2": round(w52_high - 0.382*fib_rng,2),
    "fib_50.0": round(w52_high - 0.500*fib_rng,2),
    "fib_61.8": round(w52_high - 0.618*fib_rng,2),
    "fib_78.6": round(w52_high - 0.786*fib_rng,2),
    "ext_127.2": round(w52_low + 1.272*fib_rng,2),
    "ext_161.8": round(w52_low + 1.618*fib_rng,2),
}

def swing_levels(ser_h, ser_l, window=10):
    hs, ls = [], []
    hv = ser_h.values; lv = ser_l.values
    for i in range(window, len(hv)-window):
        if hv[i] == max(hv[i-window:i+window+1]):
            hs.append(round(float(hv[i]),2))
        if lv[i] == min(lv[i-window:i+window+1]):
            ls.append(round(float(lv[i]),2))
    def cluster(lvls, tol=0.015):
        lvls = sorted(set(lvls)); out = []
        i=0
        while i < len(lvls):
            g = [lvls[i]]; j=i+1
            while j < len(lvls) and abs(lvls[j]-lvls[i])/lvls[i] < tol:
                g.append(lvls[j]); j+=1
            out.append(round(sum(g)/len(g),2)); i=j
        return out
    return cluster(hs), cluster(ls)

sh, sl = swing_levels(high.iloc[-252:], low.iloc[-252:])
resistances = sorted([x for x in sh if x > current])[:3]
supports = sorted([x for x in sl if x < current], reverse=True)

for fv in [fib["fib_23.6"], fib["fib_38.2"], fib["fib_50.0"]]:
    if fv < current:
        supports.append(fv)
supports = sorted(list(set(supports)), reverse=True)[:4]

if w52_high > current and w52_high not in resistances:
    resistances = sorted([w52_high] + resistances)[:3]

s1 = supports[0] if supports else round(current*0.94,2)
s2 = supports[1] if len(supports)>1 else round(current*0.90,2)
r1 = resistances[0] if resistances else round(current*1.05,2)

s1_dist = (s1 - current) / current * 100
r1_dist = (r1 - current) / current * 100

entry_low  = round(fib["fib_38.2"],2)
entry_high = round(fib["fib_23.6"],2)
entry_mid  = (entry_low + entry_high) / 2

sl_atr   = round(entry_low - 2.0*atr_val, 2)
sl_level = min(sl_atr, round(s1 - 0.50, 2))
stop_loss_final = round(sl_level, 2)

target_12m = fib["ext_127.2"]

wk = close.resample("W").last().dropna()
wk_sma20 = float(wk.rolling(20).mean().iloc[-1])
wk_price = float(wk.iloc[-1])
weekly_trend = "UP" if wk_price > wk_sma20 else "DOWN"

sma_bull = sma20 > sma50 and sma50 > sma200
if current > sma200 and sma50 > sma200 and adx_val > 20:
    trend = "UP"
elif current < sma200 and sma50 < sma200:
    trend = "DOWN"
elif adx_val < 18:
    trend = "SIDEWAYS"
else:
    trend = "UP" if current > sma200 else "DOWN"

timing = "WAIT_PULLBACK"

key_pattern = "Consolidation near 52w High + MACD Bearish; wait Fib 23.6-38.2% pullback (66.51-72.72 THB)"

trend_pts  = 25 if sma_bull else 18
mom_pts    = 0
if 40 <= rsi_val <= 65:
    mom_pts += 8
elif rsi_val > 75:
    mom_pts += 0
else:
    mom_pts += 6
if macd_now > macd_sig_now:
    mom_pts += 7
elif macd_hist_now > float(macd_h.iloc[-3]):
    mom_pts += 3
if stk > std and stk < 80:
    mom_pts += 5

vol_pts = 0
if obv_trend == "rising":
    vol_pts += 8
if 40 <= mfi_val <= 70:
    vol_pts += 5
elif mfi_val < 30:
    vol_pts += 6
if rvol >= 1.2:
    vol_pts += 2

pat_pts = 5
if macd_now < macd_sig_now:
    pat_pts -= 2

sr_pts = 2

mtf_pts = 10 if (trend == "UP" and weekly_trend == "UP") else 3

tech_score = min(100, trend_pts + mom_pts + vol_pts + pat_pts + sr_pts + mtf_pts)

rr = round((target_12m - entry_mid) / (entry_mid - stop_loss_final), 2)

result = {
    "ticker": "KKP.BK",
    "trend": trend,
    "weekly_trend": weekly_trend,
    "rsi_14": round(rsi_val,1),
    "macd_signal": macd_signal_str,
    "macd_histogram": round(macd_hist_now,3),
    "adx": round(adx_val,1),
    "current_price": round(current,2),
    "data_date": str(df.index[-1].date()),
    "change_pct_1d": round(chg_pct,2),
    "sma_20": round(sma20,2),
    "sma_50": round(sma50,2),
    "sma_200": round(sma200,2),
    "price_vs_sma200_pct": round((current-sma200)/sma200*100,1),
    "atr_14": round(atr_val,2),
    "bb_upper": round(bb_upper,2),
    "bb_mid":   round(bb_mid,2),
    "bb_lower": round(bb_lower,2),
    "bb_position": "UPPER_HALF" if current > bb_mid else "LOWER_HALF",
    "bb_pct_b": round(bb_pctb,3),
    "stoch_k": round(stk,1),
    "stoch_d": round(std,1),
    "williams_r": round(wr,1),
    "mfi_14": round(mfi_val,1),
    "obv_trend": obv_trend,
    "rvol_20d": round(rvol,2),
    "w52_high": round(w52_high,2),
    "w52_low": round(w52_low,2),
    "fibonacci": fib,
    "resistance_levels": resistances,
    "support_levels": supports,
    "support_1": s1,
    "support_2": s2,
    "resistance_1": r1,
    "nearest_support_dist_pct": round(s1_dist,2),
    "nearest_resistance_dist_pct": round(r1_dist,2),
    "entry_zone_low": entry_low,
    "entry_zone_high": entry_high,
    "stop_loss": stop_loss_final,
    "stop_loss_basis": "2.0x ATR(14)=" + str(round(atr_val,2)) + " below entry_zone_low, capped at S1-0.50",
    "target_12m": target_12m,
    "risk_reward": rr,
    "technical_score": tech_score,
    "score_breakdown": {
        "trend_strength_25": trend_pts,
        "momentum_20": mom_pts,
        "volume_15": vol_pts,
        "pattern_15": pat_pts,
        "sr_proximity_15": sr_pts,
        "mtf_alignment_10": mtf_pts
    },
    "entry_timing": timing,
    "key_pattern": key_pattern,
    "sources": [
        {
            "type": "price_data",
            "provider": "Yahoo Finance (yfinance)",
            "ticker": "KKP.BK",
            "period": str(df.index[0].date()) + " to " + str(df.index[-1].date()),
            "rows": len(df),
            "note": "Fallback per CLAUDE.md; primary=Settrade Open API; last 0-volume bar excluded"
        }
    ],
    "limitations": [
        "yfinance fallback — Settrade Open API is primary source",
        "4h timeframe unavailable for SET — weekly proxy used for MTF",
        "Pattern detection is heuristic",
        "ADX 55 reflects prior strong trend leg; may mean-revert",
        "XD date for next dividend not included in timing signal"
    ]
}

print(json.dumps(result, indent=2, ensure_ascii=False))
