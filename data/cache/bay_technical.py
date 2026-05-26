import yfinance as yf
import pandas as pd
import numpy as np
import json
import warnings
warnings.filterwarnings('ignore')

# ==========================================
# STEP 1: Load Data
# ==========================================
ticker = 'BAY.BK'
df_raw = yf.download(ticker, start='2025-01-01', end='2026-05-26', auto_adjust=True, progress=False)
set_raw = yf.download('^SET.BK', start='2025-01-01', end='2026-05-26', auto_adjust=True, progress=False)

# Flatten multi-level columns
df = pd.DataFrame({
    'Open': df_raw[('Open', 'BAY.BK')],
    'High': df_raw[('High', 'BAY.BK')],
    'Low': df_raw[('Low', 'BAY.BK')],
    'Close': df_raw[('Close', 'BAY.BK')],
    'Volume': df_raw[('Volume', 'BAY.BK')]
})

set_close = set_raw[('Close', '^SET.BK')]
print(f"BAY.BK rows: {len(df)}, Date range: {df.index[0].date()} to {df.index[-1].date()}")
print(f"Current price: {df['Close'].iloc[-1]:.2f} THB")

# ==========================================
# STEP 2: Moving Averages
# ==========================================
df['SMA20'] = df['Close'].rolling(20).mean()
df['SMA50'] = df['Close'].rolling(50).mean()
df['SMA100'] = df['Close'].rolling(100).mean()
df['SMA200'] = df['Close'].rolling(200).mean()
df['EMA12'] = df['Close'].ewm(span=12, adjust=False).mean()
df['EMA26'] = df['Close'].ewm(span=26, adjust=False).mean()

# ==========================================
# STEP 3: MACD
# ==========================================
df['MACD'] = df['EMA12'] - df['EMA26']
df['MACD_Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']

# ==========================================
# STEP 4: RSI
# ==========================================
delta = df['Close'].diff()
gain = delta.clip(lower=0)
loss = -delta.clip(upper=0)
avg_gain = gain.ewm(com=13, adjust=False).mean()
avg_loss = loss.ewm(com=13, adjust=False).mean()
rs = avg_gain / avg_loss
df['RSI14'] = 100 - (100 / (1 + rs))

# ==========================================
# STEP 5: Bollinger Bands
# ==========================================
df['BB_Mid'] = df['Close'].rolling(20).mean()
df['BB_Std'] = df['Close'].rolling(20).std()
df['BB_Upper'] = df['BB_Mid'] + 2 * df['BB_Std']
df['BB_Lower'] = df['BB_Mid'] - 2 * df['BB_Std']
df['BB_Position'] = (df['Close'] - df['BB_Lower']) / (df['BB_Upper'] - df['BB_Lower'])

# ==========================================
# STEP 6: ATR
# ==========================================
df['TR'] = np.maximum(df['High'] - df['Low'],
             np.maximum(abs(df['High'] - df['Close'].shift(1)),
                        abs(df['Low'] - df['Close'].shift(1))))
df['ATR14'] = df['TR'].ewm(com=13, adjust=False).mean()

# ==========================================
# STEP 7: ADX
# ==========================================
df['DM_Plus'] = np.where((df['High'] - df['High'].shift(1)) > (df['Low'].shift(1) - df['Low']),
                          np.maximum(df['High'] - df['High'].shift(1), 0), 0)
df['DM_Minus'] = np.where((df['Low'].shift(1) - df['Low']) > (df['High'] - df['High'].shift(1)),
                           np.maximum(df['Low'].shift(1) - df['Low'], 0), 0)
df['DI_Plus'] = 100 * (df['DM_Plus'].ewm(com=13, adjust=False).mean() / df['ATR14'])
df['DI_Minus'] = 100 * (df['DM_Minus'].ewm(com=13, adjust=False).mean() / df['ATR14'])
df['DX'] = 100 * abs(df['DI_Plus'] - df['DI_Minus']) / (df['DI_Plus'] + df['DI_Minus'])
df['ADX14'] = df['DX'].ewm(com=13, adjust=False).mean()

# ==========================================
# STEP 8: Stochastic
# ==========================================
low14 = df['Low'].rolling(14).min()
high14 = df['High'].rolling(14).max()
df['Stoch_K'] = 100 * (df['Close'] - low14) / (high14 - low14)
df['Stoch_D'] = df['Stoch_K'].rolling(3).mean()

# ==========================================
# STEP 9: Williams %R
# ==========================================
df['Williams_R'] = -100 * (high14 - df['Close']) / (high14 - low14)

# ==========================================
# STEP 10: OBV
# ==========================================
obv = [0]
for i in range(1, len(df)):
    if df['Close'].iloc[i] > df['Close'].iloc[i-1]:
        obv.append(obv[-1] + df['Volume'].iloc[i])
    elif df['Close'].iloc[i] < df['Close'].iloc[i-1]:
        obv.append(obv[-1] - df['Volume'].iloc[i])
    else:
        obv.append(obv[-1])
df['OBV'] = obv

# ==========================================
# STEP 11: Volume Analysis
# ==========================================
df['Vol_SMA20'] = df['Volume'].rolling(20).mean()
df['RVOL'] = df['Volume'] / df['Vol_SMA20']

# ==========================================
# STEP 12: Ichimoku Cloud
# ==========================================
df['Tenkan'] = (df['High'].rolling(9).max() + df['Low'].rolling(9).min()) / 2
df['Kijun'] = (df['High'].rolling(26).max() + df['Low'].rolling(26).min()) / 2
df['Span_A'] = ((df['Tenkan'] + df['Kijun']) / 2).shift(26)
df['Span_B'] = ((df['High'].rolling(52).max() + df['Low'].rolling(52).min()) / 2).shift(26)
df['Chikou'] = df['Close'].shift(-26)

# ==========================================
# STEP 13: Swing Highs/Lows for S/R detection
# ==========================================
def find_swing_highs(series, window=5):
    swings = []
    for i in range(window, len(series) - window):
        if series.iloc[i] == series.iloc[i-window:i+window+1].max():
            swings.append((series.index[i], series.iloc[i]))
    return swings

def find_swing_lows(series, window=5):
    swings = []
    for i in range(window, len(series) - window):
        if series.iloc[i] == series.iloc[i-window:i+window+1].min():
            swings.append((series.index[i], series.iloc[i]))
    return swings

# Use last 252 days
df_252 = df.tail(252)
swing_highs = find_swing_highs(df_252['High'], window=5)
swing_lows = find_swing_lows(df_252['Low'], window=5)

high_52w = df_252['High'].max()
low_52w = df_252['Low'].min()

current_price = df['Close'].iloc[-1]

# Cluster S/R levels (round to 0.25 THB increments for SET)
def cluster_levels(levels, tolerance=0.75):
    if not levels:
        return []
    sorted_levels = sorted(set([round(l, 2) for _, l in levels]))
    clusters = []
    current_cluster = [sorted_levels[0]]
    for level in sorted_levels[1:]:
        if level - current_cluster[-1] <= tolerance:
            current_cluster.append(level)
        else:
            clusters.append(round(sum(current_cluster)/len(current_cluster), 2))
            current_cluster = [level]
    clusters.append(round(sum(current_cluster)/len(current_cluster), 2))
    return clusters

resistance_levels = [l for l in cluster_levels(swing_highs, 0.75) if l > current_price]
support_levels = [l for l in cluster_levels(swing_lows, 0.75) if l < current_price]

resistance_levels = sorted(resistance_levels)[:4]
support_levels = sorted(support_levels, reverse=True)[:4]

print(f"\n52-week High: {high_52w:.2f}")
print(f"52-week Low: {low_52w:.2f}")
print(f"Resistance levels: {resistance_levels}")
print(f"Support levels: {support_levels}")

# ==========================================
# STEP 14: Fibonacci Retracement
# ==========================================
# Find the major swing from 52w low to 52w high (or recent significant swing)
# Find the most recent major swing
df_252_sorted = df_252.copy()

# Find recent significant swing: look for 20%+ move
# Identify: last major low -> last major high OR last major high -> last major low
# For uptrend context, find the last major low before the uptrend started
# Given 6m return +21.4%, we identify swing low ~6m ago to recent high
idx_6m = df.index[-1] - pd.DateOffset(months=6)
df_6m = df[df.index >= idx_6m]
swing_low_6m = df_6m['Low'].min()
swing_low_6m_date = df_6m['Low'].idxmin()
swing_high_6m = df_6m['High'].max()
swing_high_6m_date = df_6m['High'].idxmax()

fib_range = swing_high_6m - swing_low_6m
fib_levels = {
    '0.0%': swing_high_6m,
    '23.6%': swing_high_6m - 0.236 * fib_range,
    '38.2%': swing_high_6m - 0.382 * fib_range,
    '50.0%': swing_high_6m - 0.500 * fib_range,
    '61.8%': swing_high_6m - 0.618 * fib_range,
    '78.6%': swing_high_6m - 0.786 * fib_range,
    '100%': swing_low_6m
}

print(f"\nFibonacci Swing: Low={swing_low_6m:.2f} ({swing_low_6m_date.date()}) to High={swing_high_6m:.2f} ({swing_high_6m_date.date()})")
for k, v in fib_levels.items():
    print(f"  Fib {k}: {v:.2f}")

# ==========================================
# STEP 15: Relative Strength vs SET
# ==========================================
idx_6m = df.index[-1] - pd.DateOffset(months=6)
bay_6m_start = df[df.index >= idx_6m]['Close'].iloc[0]
bay_6m_return = (current_price / bay_6m_start - 1) * 100

set_aligned = set_close[set_close.index >= idx_6m]
set_6m_start = set_aligned.iloc[0]
set_6m_end = set_aligned.iloc[-1]
set_6m_return = (set_6m_end / set_6m_start - 1) * 100

rs_6m = bay_6m_return - set_6m_return
print(f"\nRelative Strength (6m):")
print(f"  BAY.BK: {bay_6m_return:.1f}%")
print(f"  SET Index: {set_6m_return:.1f}%")
print(f"  RS vs SET: {rs_6m:+.1f}%")

# ==========================================
# STEP 16: Print all current values
# ==========================================
last = df.iloc[-1]
prev5 = df.iloc[-5]

print(f"\n=== CURRENT INDICATOR VALUES ({df.index[-1].date()}) ===")
print(f"Close: {last['Close']:.2f}")
print(f"SMA20: {last['SMA20']:.2f}")
print(f"SMA50: {last['SMA50']:.2f}")
print(f"SMA100: {last['SMA100']:.2f}")
print(f"SMA200: {last['SMA200']:.2f}")
print(f"EMA12: {last['EMA12']:.2f} | EMA26: {last['EMA26']:.2f}")
print(f"RSI14: {last['RSI14']:.1f}")
print(f"MACD: {last['MACD']:.4f} | Signal: {last['MACD_Signal']:.4f} | Hist: {last['MACD_Hist']:.4f}")
print(f"BB_Upper: {last['BB_Upper']:.2f} | BB_Mid: {last['BB_Mid']:.2f} | BB_Lower: {last['BB_Lower']:.2f}")
print(f"BB_Position: {last['BB_Position']:.2%}")
print(f"ATR14: {last['ATR14']:.3f}")
print(f"ADX14: {last['ADX14']:.1f} | DI+: {last['DI_Plus']:.1f} | DI-: {last['DI_Minus']:.1f}")
print(f"Stoch_K: {last['Stoch_K']:.1f} | Stoch_D: {last['Stoch_D']:.1f}")
print(f"Williams_R: {last['Williams_R']:.1f}")
print(f"RVOL (last): {last['RVOL']:.2f}")
print(f"OBV_20d_change: {df['OBV'].iloc[-1] - df['OBV'].iloc[-20]:,.0f}")
print(f"Tenkan: {last['Tenkan']:.2f} | Kijun: {last['Kijun']:.2f}")

span_a_current = (last['Tenkan'] + last['Kijun']) / 2
span_b_current = (df['High'].rolling(52).max().iloc[-1] + df['Low'].rolling(52).min().iloc[-1]) / 2
cloud_top = max(span_a_current, span_b_current)
cloud_bot = min(span_a_current, span_b_current)
print(f"Cloud (equiv): Top={cloud_top:.2f}, Bot={cloud_bot:.2f}")
print(f"Price vs Cloud: {'ABOVE' if last['Close'] > cloud_top else 'INSIDE' if last['Close'] > cloud_bot else 'BELOW'}")

# Check MACD crossover (last 10 days)
macd_cross_days = None
for i in range(1, 11):
    curr_hist = df['MACD_Hist'].iloc[-i]
    prev_hist = df['MACD_Hist'].iloc[-i-1]
    if prev_hist < 0 and curr_hist > 0:
        macd_cross_days = i
        print(f"MACD bullish crossover: {i} days ago")
        break
    elif prev_hist > 0 and curr_hist < 0:
        macd_cross_days = -i
        print(f"MACD bearish crossover: {i} days ago")
        break

# Check Tenkan/Kijun cross
tk_cross = "no_recent_cross"
for i in range(1, 11):
    curr_diff = df['Tenkan'].iloc[-i] - df['Kijun'].iloc[-i]
    prev_diff = df['Tenkan'].iloc[-i-1] - df['Kijun'].iloc[-i-1]
    if prev_diff < 0 and curr_diff > 0:
        tk_cross = f"bullish_cross_{i}d_ago"
        break
    elif prev_diff > 0 and curr_diff < 0:
        tk_cross = f"bearish_cross_{i}d_ago"
        break
print(f"Tenkan/Kijun cross: {tk_cross}")

# Price above all MAs?
ma_alignment = "bullish" if (last['Close'] > last['SMA20'] > last['SMA50'] > last['SMA100']) else "mixed"
if last['Close'] > last['SMA200']:
    ma_alignment += "_above_200"
print(f"MA Alignment: {ma_alignment}")

# ==========================================
# STEP 17: Pattern Detection
# ==========================================
print("\n=== PATTERN DETECTION ===")
# Check for recent price action patterns
recent_50 = df.tail(50)

# Bull flag: strong rally (10%+) followed by consolidation
recent_20 = df.tail(20)
price_range_20 = (recent_20['High'].max() - recent_20['Low'].min()) / recent_20['Low'].min() * 100
pole_20 = df.tail(40).head(20)
pole_gain = (pole_20['Close'].iloc[-1] / pole_20['Close'].iloc[0] - 1) * 100
print(f"  Last 20d range: {price_range_20:.1f}%")
print(f"  Prior 20d move (pole): {pole_gain:.1f}%")

# Last 5 days - consolidation check
last5_range = (df.tail(5)['High'].max() - df.tail(5)['Low'].min()) / last['Close'] * 100
print(f"  Last 5d range: {last5_range:.1f}%")

# Check volume trend
vol_increasing = df['Volume'].tail(5).mean() > df['Volume'].tail(20).mean()
print(f"  Volume last 5d vs 20d avg: {'Higher' if vol_increasing else 'Lower'}")

# Print last 30 closes for pattern inspection
print("\nLast 30 closes:")
print(df['Close'].tail(30).to_string())

print("\nLast 30 volumes:")
print(df['Volume'].tail(30).to_string())
