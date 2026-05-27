#!/usr/bin/env python3
"""
update-indexes.py — Regenerate all index files from source of truth.
Run automatically via PostToolUse hook (on Write/Edit to state/ or data/cache/).
Also safe to run manually: python scripts/update-indexes.py

Generates:
  state/INDEX.md          <- from state/portfolio.json + state/watchlist.json
  data/cache/INDEX.json   <- from data/cache/*.json metadata
"""

import json
import os
import glob
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

# Project root = parent of this script's directory
ROOT = Path(__file__).parent.parent
STATE_DIR = ROOT / "state"
CACHE_DIR = ROOT / "data" / "cache"
TZ_BKK = timezone(timedelta(hours=7))


# ─── 1. STATE INDEX ─────────────────────────────────────────────────────────

def build_state_index():
    """Generate state/INDEX.md from portfolio.json + watchlist.json."""
    portfolio_path = STATE_DIR / "portfolio.json"
    watchlist_path = STATE_DIR / "watchlist.json"

    if not portfolio_path.exists():
        print("[update-indexes] WARN: state/portfolio.json not found, skipping state index")
        return

    with open(portfolio_path, encoding="utf-8") as f:
        p = json.load(f)

    watchlist_items = []
    if watchlist_path.exists():
        with open(watchlist_path, encoding="utf-8") as f:
            w = json.load(f)
        watchlist_items = w.get("watchlist", [])

    now = datetime.now(TZ_BKK).isoformat(timespec="minutes")
    holdings = p.get("holdings", [])
    cash_thb = p.get("cash", {}).get("thb", 0)
    targets = p.get("portfolio_targets", {})
    perf = p.get("performance_tracking", {})
    fx = p.get("_fx_rate_usdthb", 36.8)

    # Estimate cost-basis total (no live prices)
    cost_total_thb = cash_thb
    for h in holdings:
        cost = h.get("avg_cost", 0) * h.get("shares", 0)
        if h.get("market") == "US":
            cost *= fx
        cost_total_thb += cost

    cash_pct = (cash_thb / cost_total_thb * 100) if cost_total_thb > 0 else 0

    # Build holding lines
    holding_lines = []
    for h in holdings:
        ticker   = h.get("ticker", "?")
        market   = h.get("market", "?")
        sector   = h.get("sector", "?")[:12]
        horizon  = h.get("horizon", "?")[:10]
        stop     = h.get("stop_loss", "?")
        target   = h.get("target_price", "?")
        review   = h.get("review_date", "?")
        entry    = h.get("entry_date", "?")
        cost     = h.get("avg_cost", 0) * h.get("shares", 0)
        if h.get("market") == "US":
            weight_pct = (cost * fx / cost_total_thb * 100) if cost_total_thb > 0 else 0
        else:
            weight_pct = (cost / cost_total_thb * 100) if cost_total_thb > 0 else 0
        holding_lines.append(
            f"  {ticker:<12} {market:<4} {sector:<14} {horizon:<12} "
            f"wt:{weight_pct:>4.1f}%  cost:{h.get('avg_cost')}  "
            f"stop:{stop}  target:{target}  review:{review}"
        )

    # Build watchlist lines
    wl_summary = []
    for w in watchlist_items:
        ticker = w.get("ticker", "?")
        tc = w.get("trigger_condition", {})
        tc_type = tc.get("type", "?")
        if tc_type == "support_bounce":
            cond = f"price<{tc.get('price_below','?')}"
        elif tc_type == "breakout":
            cond = f"price>{tc.get('price_above','?')}"
        elif tc_type == "value_threshold":
            parts = []
            if "pe_below" in tc: parts.append(f"P/E<{tc['pe_below']}")
            if "pb_below" in tc: parts.append(f"P/B<{tc['pb_below']}")
            cond = "+".join(parts)
        else:
            cond = tc_type
        alloc = w.get("max_allocation_when_triggered_pct", "?")
        wl_summary.append(f"{ticker}({cond},max:{alloc}%)")

    peak_val = perf.get("peak_value_thb", 0)
    inception_val = perf.get("inception_value_thb", 0)
    peak_date = perf.get("peak_date", "?")

    lines = [
        f"# Portfolio Index",
        f"Updated: {now} | Source: state/portfolio.json",
        f"",
        f"## Summary",
        f"  Holdings : {len(holdings)}",
        f"  Cash     : {cash_thb:,.0f} THB ({cash_pct:.1f}% of cost basis)",
        f"  FX       : USD/THB {fx}",
        f"  Peak     : {peak_val:,.0f} THB on {peak_date}",
        f"  Inception: {inception_val:,.0f} THB on {perf.get('inception_date','?')}",
        f"",
        f"## Holdings",
    ]
    lines.extend(holding_lines)
    lines += [
        f"",
        f"## Watchlist ({len(watchlist_items)} items)",
        f"  " + "  |  ".join(wl_summary) if wl_summary else "  (empty)",
        f"",
        f"## Risk Limits (→ full: state/portfolio.json → portfolio_targets)",
        f"  max_position:{targets.get('max_single_position_pct',8)}%  "
        f"max_sector:{targets.get('max_sector_concentration_pct',25)}%  "
        f"min_cash:{targets.get('min_cash_buffer_pct',5)}%  "
        f"risk_per_trade:{targets.get('risk_per_trade_pct',1.5)}%",
        f"  drawdown_alert:{targets.get('max_drawdown_alert_pct',15)}%  "
        f"drawdown_hard_stop:{targets.get('max_drawdown_hard_stop_pct',20)}%",
        f"",
        f"## Usage",
        f"  Agents: read this file for quick context.",
        f"  Load state/portfolio.json only when you need per-position details.",
    ]

    out_path = STATE_DIR / "INDEX.md"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[update-indexes] OK state/INDEX.md updated ({len(holdings)} holdings, {len(watchlist_items)} watchlist)")


# ─── 2. CACHE INDEX ──────────────────────────────────────────────────────────

# TTL rules by file pattern (hours)
CACHE_TTL = {
    "technical": 24,
    "fundamental": 24 * 7,   # 7 days (quarterly filings)
    "screener":   24,
    "news":        1,
    "macro":       6,
    "dividend":   24,
    "analysis":   24,
}

def infer_ttl(filename: str) -> int:
    fname = filename.lower()
    for key, ttl in CACHE_TTL.items():
        if key in fname:
            return ttl
    return 24  # default 24h

def build_cache_index():
    """Generate data/cache/INDEX.json from *.json files in data/cache/."""
    if not CACHE_DIR.exists():
        print("[update-indexes] WARN: data/cache/ not found, skipping cache index")
        return

    now = datetime.now(TZ_BKK)
    index = {"_updated": now.isoformat(timespec="minutes"), "_tz": "Asia/Bangkok", "files": {}}

    for json_file in sorted(CACHE_DIR.glob("*.json")):
        if json_file.name == "INDEX.json":
            continue
        stat = json_file.stat()
        mtime = datetime.fromtimestamp(stat.st_mtime, tz=TZ_BKK)
        ttl_h = infer_ttl(json_file.name)
        age_h = (now - mtime).total_seconds() / 3600
        expired = age_h > ttl_h

        # Try to extract ticker from filename (e.g. "BAY_BK_technical_2026-05-26.json")
        parts = json_file.stem.split("_")
        ticker_guess = parts[0] if parts else json_file.stem
        if len(parts) >= 2 and parts[1].upper() in ("BK", "BX"):
            ticker_guess = f"{parts[0]}.BK"

        index["files"][json_file.name] = {
            "ticker":   ticker_guess,
            "modified": mtime.strftime("%Y-%m-%dT%H:%M"),
            "age_h":    round(age_h, 1),
            "ttl_h":    ttl_h,
            "expired":  expired,
            "size_kb":  round(stat.st_size / 1024, 1),
        }

    out_path = CACHE_DIR / "INDEX.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)

    total = len(index["files"])
    expired_count = sum(1 for v in index["files"].values() if v["expired"])
    print(f"[update-indexes] OK data/cache/INDEX.json updated ({total} files, {expired_count} expired)")


# ─── 3. MAIN ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(f"[update-indexes] Running at {datetime.now(TZ_BKK).strftime('%Y-%m-%d %H:%M:%S %Z')}")
    build_state_index()
    build_cache_index()
    print("[update-indexes] Done.")
