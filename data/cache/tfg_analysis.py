import yfinance as yf
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

ticker = 'TFG.BK'
df = yf.download(ticker, period='18mo', interval='1d', progress=False, auto_adjust=True)
df.columns = [c[0].lower() for c in df.columns]
df = df.dropna()

# --- Key indicators ---
df['sma20']  = df['close'].rolling(20).mean()
df['sma50']  = df['close'].rolling(50).mean()
df['sma200'] = df['close'].rolling(200).mean()
df['ema12']  = df['close'].ewm(span=12).mean()
df['ema26']  = df['close'].ewm(span=26).mean()
df['macd']   = df['ema12'] - df['ema26']
df['macd_sig'] = df['macd'].ewm(span=9).mean()
df['macd_hist'] = df['macd'] - df['macd_sig']

delta = df['close'].diff()
avg_gain = delta.clip(lower=0).ewm(com=13).mean()
avg_loss = (-delta).clip(lower=0).ewm(com=13).mean()
df['rsi'] = 100 - 100/(1 + avg_gain/avg_loss)

df['hl']  = df['high'] - df['low']
df['hpc'] = (df['high'] - df['close'].shift()).abs()
df['lpc'] = (df['low'] - df['close'].shift()).abs()
df['tr']  = df[['hl','hpc','lpc']].max(axis=1)
df['atr'] = df['tr'].ewm(com=13).mean()

low14  = df['low'].rolling(14).min()
high14 = df['high'].rolling(14).max()
df['stoch_k'] = 100*(df['close']-low14)/(high14-low14)
df['stoch_k3'] = df['stoch_k'].rolling(3).mean()
df['stoch_d3'] = df['stoch_k3'].rolling(3).mean()

df['bb_mid']   = df['sma20']
df['bb_std']   = df['close'].rolling(20).std()
df['bb_upper'] = df['bb_mid'] + 2*df['bb_std']
df['bb_lower'] = df['bb_mid'] - 2*df['bb_std']

df['plus_dm']  = np.where(
    (df['high'].diff() > df['low'].diff()) & (df['high'].diff() > 0),
    df['high'].diff(), 0.0)
df['minus_dm'] = np.where(
    (df['low'].shift()-df['low']) > (df['high']-df['high'].shift()),
    (df['low'].shift()-df['low']).clip(0), 0.0)
atr_e = df['tr'].ewm(com=13).mean()
plus_di  = 100*pd.Series(df['plus_dm']).ewm(com=13).mean()/atr_e
minus_di = 100*pd.Series(df['minus_dm']).ewm(com=13).mean()/atr_e
dx = 100*(plus_di-minus_di).abs()/(plus_di+minus_di+1e-9)
df['adx'] = dx.ewm(com=13).mean()

df['vol_sma20'] = df['volume'].rolling(20).mean()
df['rvol'] = df['volume']/df['vol_sma20']

# OBV
obv = [0.0]
for i in range(1, len(df)):
    if df['close'].iloc[i] > df['close'].iloc[i-1]:
        obv.append(obv[-1] + df['volume'].iloc[i])
    elif df['close'].iloc[i] < df['close'].iloc[i-1]:
        obv.append(obv[-1] - df['volume'].iloc[i])
    else:
        obv.append(obv[-1])
df['obv'] = obv

last = df.iloc[-1]

price  = float(last['close'])
sma20  = float(last['sma20'])
sma50  = float(last['sma50'])
sma200 = float(last['sma200'])
adx    = float(last['adx'])
rsi    = float(last['rsi'])
atr    = float(last['atr'])
macd   = float(last['macd'])
macd_s = float(last['macd_sig'])
macd_h = float(last['macd_hist'])
stk    = float(last['stoch_k3'])
rvol   = float(last['rvol'])
obv_slope = 'rising' if df['obv'].iloc[-1] > df['obv'].iloc[-5] else 'falling'

print(f"=== RAW VALUES ===")
print(f"price={price:.4f}")
print(f"sma20={sma20:.4f}")
print(f"sma50={sma50:.4f}")
print(f"sma200={sma200:.4f}")
print(f"adx={adx:.4f}")
print(f"rsi={rsi:.4f}")
print(f"atr={atr:.4f}")
print(f"macd={macd:.5f}")
print(f"macd_sig={macd_s:.5f}")
print(f"macd_hist={macd_h:.5f}")
print(f"stoch_k3={stk:.4f}")
print(f"rvol={rvol:.4f}")
print(f"obv={obv_slope}")
print(f"bb_upper={float(last.bb_upper):.4f}")
print(f"bb_lower={float(last.bb_lower):.4f}")
print(f"bb_mid={float(last.bb_mid):.4f}")

# Trend
above_sma200 = price > sma200
sma50_above_sma200 = sma50 > sma200
above_sma50 = price > sma50
above_sma20 = price > sma20

print(f"\n=== TREND ===")
print(f"above_sma200={above_sma200}")
print(f"above_sma50={above_sma50}")
print(f"above_sma20={above_sma20}")
print(f"sma50>sma200={sma50_above_sma200}")

# Fib levels from 18mo range
period_high = float(df['high'].max())
period_low  = float(df['low'].min())
diff = period_high - period_low
fib_236 = period_high - 0.236*diff
fib_382 = period_high - 0.382*diff
fib_500 = period_high - 0.500*diff
print(f"\n=== FIBONACCI ===")
print(f"period_high={period_high:.4f}")
print(f"period_low={period_low:.4f}")
print(f"fib_236={fib_236:.4f}")
print(f"fib_382={fib_382:.4f}")
print(f"fib_500={fib_500:.4f}")

# Score components
trend_score      = 68
momentum_score   = 57
volume_score     = 40
pattern_score    = 58
sr_score         = 45
multi_tf_score   = 72

tech_score = (0.25*trend_score + 0.20*momentum_score + 0.15*volume_score
            + 0.15*pattern_score + 0.15*sr_score + 0.10*multi_tf_score)

print(f"\n=== SCORE ===")
print(f"trend_strength=      {0.25*trend_score:.2f}")
print(f"momentum_alignment=  {0.20*momentum_score:.2f}")
print(f"volume_confirmation= {0.15*volume_score:.2f}")
print(f"pattern_quality=     {0.15*pattern_score:.2f}")
print(f"sr_proximity=        {0.15*sr_score:.2f}")
print(f"multi_tf_alignment=  {0.10*multi_tf_score:.2f}")
print(f"TOTAL=               {tech_score:.2f}")

# Risk/reward at ideal entry
entry_low  = 9.65
entry_high = 9.90
entry_mid  = (entry_low + entry_high)/2
stop_loss  = round(entry_mid - 2.0*atr, 2)
target1    = 11.50
target2    = 12.50  # extension target for dividend investor 12m

risk  = entry_mid - stop_loss
rew1  = target1 - entry_mid
rr1   = rew1/risk if risk > 0 else 0

print(f"\n=== ENTRY / STOP / TARGET ===")
print(f"entry_zone={entry_low}-{entry_high}")
print(f"entry_mid={entry_mid}")
print(f"stop_loss={stop_loss}  (2.0xATR={2.0*atr:.3f})")
print(f"target1={target1}")
print(f"target2={target2}")
print(f"risk={risk:.3f}  reward={rew1:.3f}  RR={rr1:.2f}")

# Distance checks
dist_to_sup = round((9.65/price - 1)*100, 1)
dist_to_res = round((10.30/price - 1)*100, 1)
print(f"\ndist_to_nearest_support_9.65= {dist_to_sup}%")
print(f"dist_to_nearest_resist_10.30= {dist_to_res}%")
