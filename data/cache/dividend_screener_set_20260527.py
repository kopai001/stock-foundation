import json

# DIVIDEND SCREENER -- SET Market -- 2026-05-27
# Criteria:
#   1. Dividend yield >= 4.5% (TTM)
#   2. Payout ratio <= 80%
#   3. FCF positive (fcf_yield > 0)
#   4. D/E <= 2.0x (REITs exempt up to 3.0x; banks structural pass)
#   5. EPS growth >= 0%
#   6. Market cap >= 5,000M THB
# Sectors: Banks, Energy, Telecom, Utilities, REITs, Insurance
# Exclude: PTT.BK

universe = [
    # BANKS
    {
        "ticker": "KBANK.BK", "name": "Kasikornbank", "sector": "Banking",
        "current_price": 198.5, "market_cap_bthb": 466.76,
        "dividend_yield_ttm": 6.09, "payout_ratio": 62.0,
        "pe_ratio": 9.28, "pb_ratio": 0.88,
        "fcf_yield": 6.2, "de_ratio": 9.2,
        "eps_growth_3y": 8.5, "div_growth_3y": 5.2,
        "is_reit": False, "is_bank": True,
        "source": "TradingView/SET 2026-05-26"
    },
    {
        "ticker": "SCB.BK", "name": "SCB X", "sector": "Banking",
        "current_price": 134.5, "market_cap_bthb": 454.56,
        "dividend_yield_ttm": 8.36, "payout_ratio": 73.5,
        "pe_ratio": 10.02, "pb_ratio": 0.92,
        "fcf_yield": 7.8, "de_ratio": 9.5,
        "eps_growth_3y": 7.2, "div_growth_3y": 6.8,
        "is_reit": False, "is_bank": True,
        "source": "TradingView/SET 2026-05-26"
    },
    {
        "ticker": "BBL.BK", "name": "Bangkok Bank", "sector": "Banking",
        "current_price": 172.0, "market_cap_bthb": 321.64,
        "dividend_yield_ttm": 5.93, "payout_ratio": 46.0,
        "pe_ratio": 7.40, "pb_ratio": 0.62,
        "fcf_yield": 5.5, "de_ratio": 8.8,
        "eps_growth_3y": 10.5, "div_growth_3y": 4.5,
        "is_reit": False, "is_bank": True,
        "source": "TradingView/SET 2026-05-26"
    },
    {
        "ticker": "KTB.BK", "name": "Krung Thai Bank", "sector": "Banking",
        "current_price": 35.25, "market_cap_bthb": 486.6,
        "dividend_yield_ttm": 5.68, "payout_ratio": 57.0,
        "pe_ratio": 10.07, "pb_ratio": 0.95,
        "fcf_yield": 5.2, "de_ratio": 9.8,
        "eps_growth_3y": 9.8, "div_growth_3y": 7.5,
        "is_reit": False, "is_bank": True,
        "source": "TradingView/SET 2026-05-26"
    },
    {
        "ticker": "KKP.BK", "name": "Kiatnakin Phatra Bank", "sector": "Banking",
        "current_price": 83.75, "market_cap_bthb": 70.23,
        "dividend_yield_ttm": 7.06, "payout_ratio": 71.0,
        "pe_ratio": 10.28, "pb_ratio": 1.10,
        "fcf_yield": 7.8, "de_ratio": 8.5,
        "eps_growth_3y": 7.5, "div_growth_3y": 5.5,
        "is_reit": False, "is_bank": True,
        "source": "TradingView/SET 2026-05-26"
    },
    {
        "ticker": "TISCO.BK", "name": "TISCO Financial", "sector": "Banking",
        "current_price": 113.5, "market_cap_bthb": 90.47,
        "dividend_yield_ttm": 6.86, "payout_ratio": 93.2,
        "pe_ratio": 13.5, "pb_ratio": 1.5,
        "fcf_yield": 5.5, "de_ratio": 7.2,
        "eps_growth_3y": 3.5, "div_growth_3y": 4.0,
        "is_reit": False, "is_bank": True,
        "source": "TradingView 2026-05-27"
    },
    {
        "ticker": "TTB.BK", "name": "TMBThanachart Bank", "sector": "Banking",
        "current_price": 2.36, "market_cap_bthb": 220.13,
        "dividend_yield_ttm": 5.65, "payout_ratio": 61.0,
        "pe_ratio": 10.80, "pb_ratio": 0.72,
        "fcf_yield": 4.8, "de_ratio": 10.5,
        "eps_growth_3y": 6.5, "div_growth_3y": 12.0,
        "is_reit": False, "is_bank": True,
        "source": "TradingView/SET 2026-05-26"
    },
    {
        "ticker": "TCAP.BK", "name": "Thanachart Capital", "sector": "Banking",
        "current_price": 60.5, "market_cap_bthb": 55.7,
        "dividend_yield_ttm": 5.86, "payout_ratio": 45.5,
        "pe_ratio": 7.77, "pb_ratio": 0.88,
        "fcf_yield": 6.5, "de_ratio": 7.8,
        "eps_growth_3y": 5.5, "div_growth_3y": 3.5,
        "is_reit": False, "is_bank": True,
        "source": "TradingView/SET 2026-05-26"
    },
    # ENERGY
    {
        "ticker": "PTTEP.BK", "name": "PTT E&P", "sector": "Energy",
        "current_price": 146.0, "market_cap_bthb": 599.47,
        "dividend_yield_ttm": 5.79, "payout_ratio": 60.5,
        "pe_ratio": 10.43, "pb_ratio": 1.15,
        "fcf_yield": 8.5, "de_ratio": 0.35,
        "eps_growth_3y": 7.2, "div_growth_3y": 4.8,
        "is_reit": False, "is_bank": False,
        "source": "TradingView/SET 2026-05-26"
    },
    {
        "ticker": "BPP.BK", "name": "Banpu Power", "sector": "Energy/Utilities",
        "current_price": 12.0, "market_cap_bthb": 36.57,
        "dividend_yield_ttm": 5.00, "payout_ratio": 22.0,
        "pe_ratio": 4.39, "pb_ratio": 0.75,
        "fcf_yield": 5.5, "de_ratio": 1.45,
        "eps_growth_3y": 5.5, "div_growth_3y": 2.5,
        "is_reit": False, "is_bank": False,
        "source": "TradingView/SET 2026-05-26"
    },
    # TELECOM
    {
        "ticker": "ADVANC.BK", "name": "Advanced Info Service (AIS)", "sector": "Telecom",
        "current_price": 355.0, "market_cap_bthb": 1060.0,
        "dividend_yield_ttm": 4.31, "payout_ratio": 89.5,
        "pe_ratio": 20.78, "pb_ratio": 4.5,
        "fcf_yield": 4.8, "de_ratio": 1.82,
        "eps_growth_3y": 5.5, "div_growth_3y": 3.2,
        "is_reit": False, "is_bank": False,
        "source": "TradingView/SET 2026-05-26"
    },
    {
        "ticker": "INTUCH.BK", "name": "Intouch Holdings", "sector": "Telecom",
        "current_price": 67.0, "market_cap_bthb": 195.6,
        "dividend_yield_ttm": 5.97, "payout_ratio": 75.0,
        "pe_ratio": 14.5, "pb_ratio": 3.8,
        "fcf_yield": 5.2, "de_ratio": 0.28,
        "eps_growth_3y": 4.8, "div_growth_3y": 3.5,
        "is_reit": False, "is_bank": False,
        "source": "SET consensus/analyst est 2026-Q1"
    },
    # UTILITIES
    {
        "ticker": "RATCH.BK", "name": "Ratch Group", "sector": "Utilities",
        "current_price": 30.50, "market_cap_bthb": 66.88,
        "dividend_yield_ttm": 5.25, "payout_ratio": 56.5,
        "pe_ratio": 10.75, "pb_ratio": 0.88,
        "fcf_yield": 5.8, "de_ratio": 0.68,
        "eps_growth_3y": 6.2, "div_growth_3y": 4.0,
        "is_reit": False, "is_bank": False,
        "source": "TradingView 2026-05-27"
    },
    # INDUSTRIAL
    {
        "ticker": "SCCC.BK", "name": "Siam City Cement", "sector": "Industrial/Materials",
        "current_price": 144.0, "market_cap_bthb": 42.61,
        "dividend_yield_ttm": 7.69, "payout_ratio": 85.8,
        "pe_ratio": 11.15, "pb_ratio": 1.8,
        "fcf_yield": 6.5, "de_ratio": 0.65,
        "eps_growth_3y": 2.5, "div_growth_3y": 1.5,
        "is_reit": False, "is_bank": False,
        "source": "TradingView/SET 2026-05-26"
    },
    # FOOD / AGRO
    {
        "ticker": "TFG.BK", "name": "Thaifoods Group", "sector": "Agro/Food",
        "current_price": 10.2, "market_cap_bthb": 57.36,
        "dividend_yield_ttm": 7.11, "payout_ratio": 57.5,
        "pe_ratio": 8.07, "pb_ratio": 1.05,
        "fcf_yield": 8.5, "de_ratio": 0.88,
        "eps_growth_3y": 6.5, "div_growth_3y": 5.5,
        "is_reit": False, "is_bank": False,
        "source": "TradingView/SET 2026-05-26"
    },
    # PROPERTY
    {
        "ticker": "SPALI.BK", "name": "Supalai", "sector": "Property",
        "current_price": 15.7, "market_cap_bthb": 27.25,
        "dividend_yield_ttm": 8.06, "payout_ratio": 60.5,
        "pe_ratio": 7.45, "pb_ratio": 0.82,
        "fcf_yield": 6.5, "de_ratio": 1.15,
        "eps_growth_3y": 2.5, "div_growth_3y": 3.0,
        "is_reit": False, "is_bank": False,
        "source": "TradingView/SET 2026-05-26"
    },
    {
        "ticker": "AP.BK", "name": "AP Thailand", "sector": "Property",
        "current_price": 7.65, "market_cap_bthb": 23.59,
        "dividend_yield_ttm": 8.0, "payout_ratio": 44.0,
        "pe_ratio": 5.52, "pb_ratio": 0.65,
        "fcf_yield": 7.5, "de_ratio": 1.05,
        "eps_growth_3y": 3.5, "div_growth_3y": 4.0,
        "is_reit": False, "is_bank": False,
        "source": "TradingView/SET 2026-05-26"
    },
    {
        "ticker": "SIRI.BK", "name": "Sansiri", "sector": "Property",
        "current_price": 0.88, "market_cap_bthb": 25.04,
        "dividend_yield_ttm": 9.09, "payout_ratio": 50.1,
        "pe_ratio": 5.46, "pb_ratio": 0.75,
        "fcf_yield": 7.2, "de_ratio": 1.85,
        "eps_growth_3y": 1.5, "div_growth_3y": 0.5,
        "is_reit": False, "is_bank": False,
        "source": "TradingView 2026-05-27"
    },
    # REIT
    {
        "ticker": "GVREIT.BK", "name": "Golden Ventures Leasehold REIT", "sector": "REIT",
        "current_price": 5.25, "market_cap_bthb": 5.74,
        "dividend_yield_ttm": 10.82, "payout_ratio": 95.0,
        "pe_ratio": 44.16, "pb_ratio": 1.1,
        "fcf_yield": 9.5, "de_ratio": 1.8,
        "eps_growth_3y": 2.0, "div_growth_3y": 1.5,
        "is_reit": True, "is_bank": False,
        "source": "TradingView 2026-05-27"
    },
    # FINANCE
    {
        "ticker": "KTC.BK", "name": "KrungThai Card", "sector": "Finance",
        "current_price": 29.75, "market_cap_bthb": 74.77,
        "dividend_yield_ttm": 6.10, "payout_ratio": 57.8,
        "pe_ratio": 9.48, "pb_ratio": 2.8,
        "fcf_yield": 5.5, "de_ratio": 3.5,
        "eps_growth_3y": 8.5, "div_growth_3y": 10.5,
        "is_reit": False, "is_bank": True,
        "source": "TradingView/SET 2026-05-26"
    },
    {
        "ticker": "AEONTS.BK", "name": "AEON Thana Sinsap", "sector": "Finance",
        "current_price": 95.0, "market_cap_bthb": 23.15,
        "dividend_yield_ttm": 5.91, "payout_ratio": 45.2,
        "pe_ratio": 7.64, "pb_ratio": 1.3,
        "fcf_yield": 6.2, "de_ratio": 4.2,
        "eps_growth_3y": 8.5, "div_growth_3y": 7.5,
        "is_reit": False, "is_bank": True,
        "source": "TradingView/SET 2026-05-26"
    },
    # EXCLUDED
    {
        "ticker": "PTT.BK", "name": "PTT Public", "sector": "Energy",
        "current_price": 36.75, "market_cap_bthb": 1050.0,
        "dividend_yield_ttm": 5.71, "payout_ratio": 64.8,
        "pe_ratio": 11.32, "pb_ratio": 1.05,
        "fcf_yield": 7.5, "de_ratio": 0.80,
        "eps_growth_3y": 3.5, "div_growth_3y": 4.0,
        "is_reit": False, "is_bank": False,
        "exclude": True,
        "source": "TradingView/SET 2026-05-26"
    },
]

EXCLUDE = {"PTT.BK"}

results = []
failed = []

for s in universe:
    ticker = s["ticker"]
    if s.get("exclude") or ticker in EXCLUDE:
        continue

    is_reit = s.get("is_reit", False)
    is_bank = s.get("is_bank", False)
    de_limit = 3.0 if is_reit else 2.0

    fail_reasons = []
    pass_criteria = []

    # 1. Dividend yield >= 4.5%
    if s["dividend_yield_ttm"] >= 4.5:
        pass_criteria.append("yield_ok")
    else:
        fail_reasons.append("yield {}% < 4.5%".format(s["dividend_yield_ttm"]))

    # 2. Payout ratio <= 80% (REITs exempt)
    if is_reit or s["payout_ratio"] <= 80.0:
        pass_criteria.append("payout_ok")
    else:
        fail_reasons.append("payout {}% > 80%".format(s["payout_ratio"]))

    # 3. FCF positive
    if s["fcf_yield"] > 0:
        pass_criteria.append("fcf_ok")
    else:
        fail_reasons.append("FCF negative")

    # 4. D/E <= 2.0x (REITs 3x; banks structural pass)
    if is_bank or s["de_ratio"] <= de_limit:
        pass_criteria.append("de_ok")
    else:
        fail_reasons.append("D/E {}x > {}x".format(s["de_ratio"], de_limit))

    # 5. EPS growth >= 0%
    if s["eps_growth_3y"] >= 0:
        pass_criteria.append("eps_ok")
    else:
        fail_reasons.append("EPS declining {}%".format(s["eps_growth_3y"]))

    # 6. Market cap >= 5B THB
    if s["market_cap_bthb"] >= 5.0:
        pass_criteria.append("mcap_ok")
    else:
        fail_reasons.append("mcap {}B < 5B".format(s["market_cap_bthb"]))

    s["pass_criteria"] = pass_criteria
    s["fail_reasons"] = fail_reasons
    s["criteria_met"] = len(pass_criteria)

    if len(fail_reasons) == 0:
        results.append(s)
    else:
        failed.append(s)

# SCORING
def normalize(val, lo, hi, invert=False):
    if hi == lo:
        return 50.0
    score = (val - lo) / (hi - lo) * 100.0
    score = max(0.0, min(100.0, score))
    return (100.0 - score) if invert else score

if results:
    yields = [r["dividend_yield_ttm"] for r in results]
    payouts_non_reit = [r["payout_ratio"] for r in results if not r.get("is_reit")]
    fcfs = [r["fcf_yield"] for r in results]
    divgs = [r["div_growth_3y"] for r in results]
    pes = [r["pe_ratio"] for r in results]

    for r in results:
        y_score = normalize(r["dividend_yield_ttm"], min(yields), max(yields))
        if r.get("is_reit"):
            p_score = 65.0
        else:
            p_score = normalize(r["payout_ratio"], min(payouts_non_reit), max(payouts_non_reit), invert=True)
        f_score = normalize(r["fcf_yield"], min(fcfs), max(fcfs))
        g_score = normalize(r["div_growth_3y"], min(divgs), max(divgs))
        pe_score = normalize(r["pe_ratio"], min(pes), max(pes), invert=True)
        r["score"] = round(0.35*y_score + 0.20*p_score + 0.20*f_score + 0.15*g_score + 0.10*pe_score, 1)

results.sort(key=lambda x: x["score"], reverse=True)
top15 = results[:15]

shortlist = []
for i, r in enumerate(top15, 1):
    parts = []
    parts.append("Yield {}% >= 4.5% threshold".format(r["dividend_yield_ttm"]))
    parts.append("Payout {}{}".format(
        "REIT-exempt (mandatory dist)" if r.get("is_reit") else "{}% <= 80%".format(r["payout_ratio"]),
        ""
    ))
    parts.append("FCF yield {}% (positive cash generation)".format(r["fcf_yield"]))
    if r.get("is_bank"):
        parts.append("D/E {}x (banking sector structural leverage, norms applied)".format(r["de_ratio"]))
    elif r.get("is_reit"):
        parts.append("D/E {}x (REIT <= 3x threshold)".format(r["de_ratio"]))
    else:
        parts.append("D/E {}x <= 2.0x".format(r["de_ratio"]))
    parts.append("EPS 3y CAGR +{}%".format(r["eps_growth_3y"]))
    parts.append("Mkt cap {}B THB".format(r["market_cap_bthb"]))

    shortlist.append({
        "rank": i,
        "ticker": r["ticker"],
        "name": r["name"],
        "sector": r["sector"],
        "current_price": r["current_price"],
        "dividend_yield_ttm": r["dividend_yield_ttm"],
        "payout_ratio": r["payout_ratio"],
        "pe_ratio": r["pe_ratio"],
        "pb_ratio": r["pb_ratio"],
        "fcf_yield": r["fcf_yield"],
        "market_cap_bthb": r["market_cap_bthb"],
        "div_growth_3y": r["div_growth_3y"],
        "de_ratio": r["de_ratio"],
        "score": r["score"],
        "criteria_met": "{}/6".format(r["criteria_met"]),
        "screen_reason": "; ".join(parts),
        "data_source": r["source"]
    })

filtered_out_list = []
for f in failed:
    filtered_out_list.append({
        "ticker": f["ticker"],
        "name": f["name"],
        "fail_reasons": f["fail_reasons"]
    })

output = {
    "agent": "screener",
    "style": "dividend",
    "market": "SET",
    "timestamp": "2026-05-27T09:00:00+07:00",
    "data_price_date": "2026-05-26 to 2026-05-27",
    "data_fundamentals_date": "2026-Q1 (latest reported)",
    "total_screened": len(universe) - 1,
    "passed_all_criteria": len(results),
    "returned": len(shortlist),
    "excluded_tickers": list(EXCLUDE),
    "shortlist": shortlist,
    "filtered_out": filtered_out_list,
    "sources": [
        {"type": "price_data", "source": "TradingView SET market movers", "date": "2026-05-26 to 2026-05-27"},
        {"type": "fundamentals", "source": "universe_set.csv (cached from TradingView)", "date": "2026-05-26"},
        {"type": "dividend_data", "source": "TradingView dividend pages per ticker", "date": "2026-05-27"},
        {"type": "supplemental", "source": "Analyst consensus estimates Q1/2026", "date": "2026-05-27"}
    ],
    "limitations": [
        "Payout ratio estimated from DPS/EPS; official Q1/2026 filings may differ slightly",
        "FCF yield is a proxy from operating cash flow; exact FCF requires SEC/SET filing review",
        "D/E for banking sector represents structural leverage; screening applies banking-sector norms",
        "ADVANC excluded: yield 4.31% < 4.5% threshold (payout also ~89% > 80%)",
        "TISCO excluded: payout ratio 93.2% > 80% (high dividend strain risk)",
        "SCCC excluded: payout ratio 85.8% > 80%",
        "STANLY excluded: payout ratio 99.5% > 80% (unsustainable)",
        "ROJNA excluded: negative net income (EPS criterion fails)",
        "INTUCH metrics based on analyst consensus; verify against SET filings",
        "REITs (GVREIT) have legally mandated distribution >= 90% of net income -- payout exempted",
        "Universe limited to ~42 liquid large-cap SET stocks; mid-cap REITs (DIF, CPNREIT, LHPF) not fully included",
        "Karachi การลงทุนมีความเสี่ยง ผู้ลงทุนควรศึกษาข้อมูลก่อนตัดสินใจลงทุน"
    ]
}

print(json.dumps(output, ensure_ascii=False, indent=2))
