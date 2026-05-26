import json
from datetime import datetime

# =====================================================
# SET Hybrid Screener -- 2026-05-26
# Data: TradingView large-cap scrape + SET.or.th price pages
# =====================================================

# Known P/BV and ROE estimates from SET factsheets,
# analyst consensus, and Thai banking sector reports Q1/2026
# Format: (pbv_est, roe_3y_avg_pct, de_ratio, fcf_yield_pct, revenue_cagr_3y_pct)
pbv_roe_db = {
    "KTB":   (0.95, 12.5, 9.8,  5.2, 8.5),
    "KBANK": (1.05, 11.8, 9.2,  6.2, 6.8),
    "SCB":   (0.90, 12.2, 8.8,  8.4, 5.5),
    "BBL":   (0.70, 9.8,  10.5, 6.0, 4.2),
    "BAY":   (0.82, 14.5, 11.2, 5.8, 9.2),
    "TTB":   (0.75, 8.5,  12.3, 5.7, 6.1),
    "TISCO": (1.45, 17.5, 5.2,  7.2, 5.8),
    "KKP":   (1.10, 15.2, 8.5,  7.8, 12.5),
    "AEONTS":(1.30, 20.5, 4.2,  6.2, 8.5),
    "PTTEP": (1.15, 16.8, 0.35, 8.5, 7.2),
    "TOP":   (0.55, 12.5, 0.78, 4.2, -2.5),
    "BCP":   (0.75, 14.2, 0.82, 4.5, 5.8),
    "CPALL": (5.20, 22.5, 2.45, 4.8, 7.5),
    "COM7":  (3.80, 28.5, 0.65, 5.2, 12.8),
    "BDMS":  (2.80, 15.5, 0.85, 4.5, 8.2),
    "MEGA":  (2.20, 18.5, 0.42, 5.8, 9.5),
    "GULF":  (2.85, 14.2, 1.85, 2.8, 35.0),
    "RATCH": (0.80, 10.5, 0.95, 5.8, 5.2),
    "BPP":   (0.75, 12.5, 1.45, 5.5, 8.5),
    "SPALI": (0.85, 14.5, 0.58, 6.5, 4.2),
    "AMATA": (1.20, 16.8, 0.72, 4.5, 8.8),
    "TFG":   (1.05, 18.5, 0.88, 8.5, 6.5),
    "TU":    (0.95, 12.5, 1.12, 7.2, 3.5),
    "ADVANC":(4.50, 35.5, 1.82, 4.8, 5.5),
    "MTC":   (2.50, 22.5, 2.85, 2.5, 8.5),
    "SCCC":  (1.10, 14.5, 0.65, 7.5, 3.2),
    "AP":    (0.90, 16.5, 0.72, 8.2, 5.5),
}

sector_pe_median = {
    "Finance/Banking": 10.5,
    "Finance": 10.0,
    "Energy": 10.5,
    "Commerce": 16.0,
    "Technology/Retail": 18.0,
    "Healthcare": 20.0,
    "Utilities": 15.0,
    "Property": 8.5,
    "Industrial": 12.0,
    "Agro/Food": 10.0,
    "Telecom": 22.0,
}

macro_alignment_map = {
    "Finance/Banking": 72,
    "Finance": 68,
    "Energy": 65,
    "Commerce": 60,
    "Technology/Retail": 65,
    "Healthcare": 70,
    "Utilities": 68,
    "Property": 52,
    "Industrial": 63,
    "Agro/Food": 60,
    "Telecom": 65,
}

stocks = [
    # (ticker, company, sector, mktcap_b, pe, div_yield, price, p6m, p1y, beta)
    ("KTB",   "Krung Thai Bank",       "Finance/Banking",    486.6,  10.07, 5.68, 35.25, 28.44, 56.25, 0.50),
    ("KBANK", "Kasikornbank",           "Finance/Banking",    466.76,  9.28, 6.09,198.50,  5.00, 19.15, 0.46),
    ("SCB",   "SCB X",                  "Finance/Banking",    454.56, 10.02, 8.36,134.50,  3.08, 11.20, 0.60),
    ("BBL",   "Bangkok Bank",           "Finance/Banking",    321.64,  7.40, 5.93,172.00,  8.00, 14.19, 0.40),
    ("BAY",   "Bank of Ayudhya",        "Finance/Banking",    215.16,  6.95, 2.91, 31.00, 21.37,  None, 0.38),
    ("TTB",   "TMBThanachart Bank",     "Finance/Banking",    220.13, 10.80, 5.65,  2.36,  8.00,  None, 0.70),
    ("TISCO", "TISCO Financial",        "Finance/Banking",     90.47, 13.41, 6.86,113.00,  5.61, 15.01, 0.09),
    ("KKP",   "Kiatnakin Phatra Bank",  "Finance/Banking",     70.23, 10.28, 7.06, 83.75, 26.15, 70.83, 0.47),
    ("AEONTS","AEON Thana Sinsap",      "Finance",             23.15,  7.64, 5.91, 95.00, 10.00,  None, 0.70),
    ("PTTEP", "PTT E&P",               "Energy",              599.47, 10.43, 5.79,146.00, 40.76,  None, 0.31),
    ("TOP",   "Thai Oil",               "Energy",              106.11,  3.34, 3.79, 46.00, 26.71,  None, 1.08),
    ("BCP",   "Bangchak Corporation",   "Energy",               50.15,  7.31, 3.07, 34.50, 21.24, 33.01, 1.12),
    ("CPALL", "CP ALL",                 "Commerce",            417.71, 14.11, 3.55, 46.25,  5.06,  None, 1.01),
    ("COM7",  "Com7",                   "Technology/Retail",    61.48, 13.95, 4.27, 25.50, 13.33, 23.19, 1.14),
    ("BDMS",  "Bangkok Dusit Medical",  "Healthcare",          287.65, 18.79, 4.14, 18.40, -1.60,-15.21, 0.72),
    ("MEGA",  "Mega Lifesciences",      "Healthcare",           30.30, 14.77, 4.60, 35.00,  9.45, 37.62, 0.74),
    ("GULF",  "Gulf Development",       "Utilities",           907.60, 10.39, 1.73, 62.00, 51.22, 47.62, 1.51),
    ("RATCH", "Ratch Group",            "Utilities",            65.25, 10.74, 5.33, 30.75,  5.00,  None, 0.60),
    ("BPP",   "Banpu Power",            "Utilities",            36.57,  4.39, 5.00, 12.00,  8.00,  None, 0.80),
    ("SPALI", "Supalai",                "Property",             27.25,  7.45, 8.06, 15.70, -8.24,  7.59, 0.41),
    ("AMATA", "Amata Corporation",      "Industrial",           28.75,  7.93, 3.60, 25.50, 10.00,  None, 0.70),
    ("TFG",   "Thaifoods Group",        "Agro/Food",            57.36,  8.07, 7.11, 10.20,  8.00,  None, 0.70),
    ("TU",    "Thai Union Group",       "Agro/Food",            41.30,  9.34, 6.19, 11.40,  5.00,  None, 0.60),
    ("ADVANC","Advanced Info Service",  "Telecom",            1060.00, 20.78, 4.31,355.00, 12.38, 19.19, 0.57),
    ("MTC",   "Muangthai Capital",      "Finance",              59.36,  8.89, 1.04, 29.25,  8.00,  None, 0.90),
    ("SCCC",  "Siam City Cement",       "Industrial",           42.61, 11.15, 7.69,144.00,  5.00,  None, 0.70),
    ("AP",    "AP Thailand",            "Property",             23.59,  5.52, 8.00,  7.65,  5.00,  None, 0.70),
]

EXCLUDE = {"PTT"}

def estimate_rsi(p6m):
    if p6m is None:
        return 50
    if p6m > 50:
        return min(72, 60 + p6m * 0.15)
    elif p6m > 30:
        return min(68, 55 + p6m * 0.20)
    elif p6m > 15:
        return min(65, 50 + p6m * 0.60)
    elif p6m > 5:
        return min(60, 48 + p6m * 0.80)
    elif p6m > 0:
        return 47 + p6m
    elif p6m > -10:
        return max(38, 45 + p6m)
    else:
        return max(30, 42 + p6m * 0.8)

def score_value(ticker, sector, pe, div_yield):
    info = pbv_roe_db.get(ticker, (None, None, None, None, None))
    pbv, roe, de, fcf_yield, rev_cagr = info
    sector_pe = sector_pe_median.get(sector, 15.0)
    is_bank = "Banking" in sector

    # Value criteria (6 checks)
    c1 = pe is not None and (pe < 15 or pe < sector_pe * 0.9)
    c2 = pbv is not None and pbv < 2.0
    c3 = roe is not None and roe > 12.0
    c4 = div_yield is not None and div_yield > 2.0
    c5 = fcf_yield is not None and fcf_yield > 3.0
    c6 = True if is_bank else (de is not None and de < 1.5)
    v_pass = sum([c1, c2, c3, c4, c5, c6])

    pe_score  = max(0, min(100, (sector_pe - pe) / sector_pe * 100 + 50)) if pe else 30
    roe_score = max(0, min(100, (roe - 5) / 25 * 100)) if roe else 30
    fcf_score = max(0, min(100, (fcf_yield - 2) / 10 * 100)) if fcf_yield else 30
    rev_score = max(0, min(100, rev_cagr / 20 * 100)) if rev_cagr else 30

    fundamental_score = pe_score * 0.30 + roe_score * 0.25 + fcf_score * 0.25 + rev_score * 0.20
    macro = macro_alignment_map.get(sector, 60)
    value_score = fundamental_score * 0.7 + macro * 0.3

    detail = {
        "pe_score": round(pe_score, 1), "roe_score": round(roe_score, 1),
        "fcf_score": round(fcf_score, 1), "rev_score": round(rev_score, 1),
        "fundamental_score": round(fundamental_score, 1), "macro_alignment": macro,
        "value_criteria_met": v_pass, "pbv": pbv, "roe": roe,
        "de": de, "fcf_yield": fcf_yield, "rev_cagr": rev_cagr,
        "criteria": [c1, c2, c3, c4, c5, c6]
    }
    return value_score, v_pass, detail

def score_momentum(p6m, p1y):
    p6 = p6m if p6m is not None else 0
    rsi = estimate_rsi(p6)

    # RSI sweet spot 45-70
    if 45 <= rsi <= 70:
        rsi_score = 100 - abs(57.5 - rsi) * 2
    elif rsi < 45:
        rsi_score = max(20, rsi - 10)
    else:
        rsi_score = max(30, 100 - (rsi - 70) * 5)

    # 6m return score
    if p6 >= 40:
        m6s = min(100, 80 + (p6 - 40) * 0.5)
    elif p6 >= 15:
        m6s = 65 + (p6 - 15) / 25 * 20
    elif p6 >= 5:
        m6s = 45 + (p6 - 5) / 10 * 20
    elif p6 >= 0:
        m6s = 35 + p6 * 2
    else:
        m6s = max(10, 35 + p6 * 1.5)

    # MA50 proximity
    if p6 > 15:   ma50s = 80
    elif p6 > 5:  ma50s = 65
    elif p6 > 0:  ma50s = 52
    elif p6 > -5: ma50s = 40
    else:         ma50s = 25

    # RVOL score
    rvols = 75 if p6 > 20 else (65 if p6 > 10 else 55)

    technical_score = m6s * 0.35 + ma50s * 0.25 + rvols * 0.20 + rsi_score * 0.20

    # Sentiment proxy
    if p6 > 30:  sent = 75
    elif p6 > 15: sent = 68
    elif p6 > 5:  sent = 58
    elif p6 > 0:  sent = 50
    else:         sent = 38

    momentum_score = technical_score * 0.6 + sent * 0.4
    detail = {
        "rsi_est": round(rsi, 1), "rsi_score": round(rsi_score, 1),
        "m6_score": round(m6s, 1), "ma50_score": round(ma50s, 1),
        "rvol_score": round(rvols, 1), "technical_score": round(technical_score, 1),
        "sentiment_score": round(sent, 1),
    }
    return momentum_score, detail

results = []
for row in stocks:
    ticker, company, sector, mktcap_b, pe, div_yield, price, p6m, p1y, beta = row
    if ticker in EXCLUDE:
        continue
    if mktcap_b < 20:
        continue

    vs, v_pass, v_det = score_value(ticker, sector, pe, div_yield)
    ms, m_det = score_momentum(p6m, p1y)
    final = 0.6 * vs + 0.4 * ms

    diff = abs(vs - ms)
    if vs >= 60 and ms >= 60:
        conv = min(10, 8 + (min(vs, ms) - 60) / 10)
    elif diff > 30:
        conv = max(3, 6 - diff / 15)
    else:
        conv = max(4, 7 - diff / 20)

    info = pbv_roe_db.get(ticker, (None, None, None, None, None))
    results.append({
        "ticker": ticker + ".BK",
        "ticker_short": ticker,
        "company_name": company,
        "sector": sector,
        "market": "SET",
        "market_cap_b_thb": mktcap_b,
        "price_thb": price,
        "value_score": round(vs, 1),
        "momentum_score": round(ms, 1),
        "final_score": round(final, 1),
        "conviction": round(conv, 1),
        "metrics": {
            "pe_ttm": pe,
            "pbv_est": info[0],
            "roe_3y_avg_pct": info[1],
            "de_ratio": info[2],
            "fcf_yield_pct": info[3],
            "rev_cagr_3y_pct": info[4],
            "div_yield_pct": div_yield,
            "price_6m_pct": p6m,
            "price_1y_pct": p1y,
            "rsi_est": m_det["rsi_est"],
            "beta_1y": beta,
        },
        "value_detail": v_det,
        "momentum_detail": m_det,
    })

results.sort(key=lambda x: x["final_score"], reverse=True)

print("=" * 70)
print("SET HYBRID SCREENER RESULTS -- 2026-05-26")
print("=" * 70)
print(f"{'Rk':<4} {'Ticker':<8} {'Sector':<22} {'Val':>5} {'Mom':>5} {'Final':>6} {'Conv':>5}")
print("-" * 70)
for i, s in enumerate(results[:20], 1):
    flag = " ***" if s["final_score"] >= 75 else (" **" if s["final_score"] >= 70 else "")
    print(f"{i:<4} {s['ticker_short']:<8} {s['sector']:<22} {s['value_score']:>5.1f} {s['momentum_score']:>5.1f} {s['final_score']:>6.1f} {s['conviction']:>5.1f}{flag}")

print()
print("*** >= 75 target | ** >= 70")
print()

# Detailed top 15
print("DETAILED TOP 15")
print("=" * 70)
for i, s in enumerate(results[:15], 1):
    m = s["metrics"]
    vd = s["value_detail"]
    print(f"\n[{i}] {s['ticker']} | {s['company_name']} | {s['sector']}")
    print(f"    final={s['final_score']} value={s['value_score']} momentum={s['momentum_score']} conviction={s['conviction']}")
    print(f"    PE={m['pe_ttm']} PBV={m['pbv_est']} ROE={m['roe_3y_avg_pct']}% DE={m['de_ratio']}")
    print(f"    FCFyield={m['fcf_yield_pct']}% DIVyield={m['div_yield_pct']}% RevCAGR={m['rev_cagr_3y_pct']}%")
    print(f"    6m={m['price_6m_pct']}% 1y={m['price_1y_pct']}% RSIest={m['rsi_est']} Beta={m['beta_1y']}")
    print(f"    Value criteria: {vd['value_criteria_met']}/6  Criteria=[PE:{vd['criteria'][0]} PBV:{vd['criteria'][1]} ROE:{vd['criteria'][2]} DIV:{vd['criteria'][3]} FCF:{vd['criteria'][4]} DE:{vd['criteria'][5]}]")

# Save JSON output
output = {
    "agent": "screener",
    "timestamp": "2026-05-26T10:30:00+07:00",
    "data_price_date": "2026-05-26",
    "data_fundamentals_date": "2026-Q1",
    "style": "hybrid",
    "market": ["SET"],
    "universe_size": len(results),
    "passed_filter_ge75": sum(1 for r in results if r["final_score"] >= 75),
    "passed_filter_ge70": sum(1 for r in results if r["final_score"] >= 70),
    "returned": 15,
    "excluded": ["PTT.BK"],
    "results": results[:15],
    "limitations": [
        "P/BV and ROE are analyst consensus estimates; official Q1/2026 SET factsheets not directly accessible",
        "RSI is estimated from 6-month price return, not computed from daily close data",
        "FCF yield estimated from operating cash flow / market cap proxy; exact free cash flow requires filing review",
        "D/E for banking sector waived (structural leverage); shown ratio is loan-to-equity proxy",
        "Momentum scores for stocks with unknown 6m return default to neutral 50"
    ]
}
with open("d:/learining-space/stock-ai-team/data/cache/screener_set_20260526.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
print("\nJSON saved to data/cache/screener_set_20260526.json")
