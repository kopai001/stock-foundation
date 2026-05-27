# Stock AI Team — Project Memory

> ไฟล์นี้คือ "สมองส่วนกลาง" ที่ Claude (orchestrator) และ subagents ทุกตัวอ่านอัตโนมัติทุก session
> หลักการ: เก็บเฉพาะข้อมูลที่ไม่เปลี่ยน + กฎที่ทุก agent ต้องเคารพ
> ข้อมูลที่เปลี่ยนบ่อย (พอร์ตปัจจุบัน, watchlist) เก็บใน `state/` แทน

## Index Files (อ่านก่อน — ประหยัด context)

| Index | เนื้อหา | อัพเดท |
|---|---|---|
| `.claude/AGENTS_INDEX.md` | Agent registry + dispatch order + score formula | Manual (เมื่อแก้ agent) |
| `state/INDEX.md` | Portfolio snapshot: holdings, cash%, limits, watchlist | Auto (hook ทุกครั้งที่แก้ state/*.json) |
| `data/cache/INDEX.json` | Cache manifest: ไฟล์ไหนยังสด, ไหน expired | Auto (hook ทุกครั้งที่เขียน cache) |

**กฎการอ่าน:**
- Orchestrator → อ่าน `AGENTS_INDEX.md` แทนการ list agents เอง
- ทุก agent → อ่าน `state/INDEX.md` ก่อน; load `state/portfolio.json` เต็มเฉพาะเมื่อต้องการ per-position detail
- ทุก agent → เช็ค `data/cache/INDEX.json` ก่อน fetch API; ถ้า `expired: false` → ใช้ cache file ที่มี
- **อย่าอ่าน portfolio.json / watchlist.json เต็มถ้า INDEX.md ตอบได้แล้ว**

**Auto-update:** hook PostToolUse รัน `python scripts/update-indexes.py` อัตโนมัติหลัง Write/Edit ทุกครั้ง

---

## 1. Project Identity

**ชื่อโปรเจ็กต์:** Stock AI Team — Multi-Agent Investment Analysis System
**เจ้าของ:** [ใส่ชื่อผู้ใช้]
**สไตล์การลงทุน:** Hybrid — **Value (60%) + Swing/Momentum (40%)**
**ตลาดเป้าหมาย:** SET (หุ้นไทย) + US (NYSE/NASDAQ)
**ภาษาสำหรับ output ผู้ใช้:** ภาษาไทย (ศัพท์เทคนิคใช้อังกฤษได้)
**ขอบเขตที่อนุญาต:** วิเคราะห์ + แนะนำ + ส่งสัญญาณ + ติดตามพอร์ต
**สิ่งที่ห้าม:** execute trade อัตโนมัติ, ส่งคำสั่งไปยังโบรกโดยไม่ได้รับยืนยันจากผู้ใช้

---

## 2. Hard Rules (ห้ามฝ่าฝืน)

1. **ไม่ตัดสินใจซื้อขายโดย agent เดียว** — ทุก signal ต้องผ่าน Fundamental + Technical + Risk Manager อย่างน้อย
2. **ไม่ hallucinate ตัวเลขทางการเงิน** — ทุก factual claim ต้องอ้าง source (filing page, news URL, API timestamp); ถ้าไม่มี source ให้ตอบ "ไม่มีข้อมูล"
3. **ทุกคำแนะนำต้องระบุ confidence + key risks** — ห้ามให้คำแนะนำแบบ "ซื้อแน่ๆ"
4. **Risk Manager มี veto power** — Trader agent ทำ override ไม่ได้
5. **เคารพ position limit:** max single position 8%, max sector exposure 25%, max portfolio drawdown 20% (ถ้าเกิน → หยุดส่ง buy signal)
6. **เคารพข้อจำกัดทางกฎหมาย:** ระบบนี้เป็น personal-use tool ไม่ใช่บริการที่ปรึกษาการลงทุน; ห้าม publish คำแนะนำเฉพาะหุ้นต่อบุคคลอื่นเชิงพาณิชย์โดยไม่มีใบอนุญาตจาก ก.ล.ต.
7. **Disclaimer ทุกรายงาน:** "การลงทุนมีความเสี่ยง ผู้ลงทุนควรศึกษาข้อมูลก่อนตัดสินใจลงทุน"
8. **ภาษา:** ตอบผู้ใช้เป็นภาษาไทย, log + code comment เป็นภาษาอังกฤษ

---

## 3. Style Mix Logic

เมื่อสังเคราะห์ signal สุดท้าย ใช้สูตรนี้:

```
final_score = 0.6 × value_score + 0.4 × momentum_score

โดย:
  value_score = (fundamental_score × 0.7) + (macro_alignment × 0.3)
  momentum_score = (technical_score × 0.6) + (sentiment_score × 0.4)

ทุก score normalize เป็น 0-100
```

**Decision threshold:**
- final_score ≥ 75 → STRONG BUY
- 60 ≤ final_score < 75 → BUY
- 40 ≤ final_score < 60 → HOLD / WATCH
- 25 ≤ final_score < 40 → REDUCE
- final_score < 25 → SELL / AVOID

**Conviction (1-10):** คำนวณจาก agreement ระหว่าง value และ momentum scores
- ถ้าทั้งคู่ ≥ 60 → conviction 8-10
- ถ้าต่างกันเกิน 30 จุด → conviction ≤ 5 (สัญญาณขัดแย้ง)

---

## 4. Data Source Priority (Fallback Chain)

**หุ้น US:**
1. Alpha Vantage Premium (primary, 75 req/min)
2. Finnhub (backup + news/sentiment, 60 req/min free)
3. yfinance (last resort, educational only)
4. edgartools (SEC filings, always for 10-K/10-Q/8-K)

**หุ้นไทย (SET):**
1. Settrade Open API (primary, ผ่านโบรกที่ผู้ใช้เปิดบัญชี)
2. SETSMART subscription (corporate action + reference)
3. SET website scrape (last resort, ใช้ rate limit ≤ 1 req/3s)
4. 56-1 One Report จาก sec.or.th/onereport (สำหรับ filings)

**ข่าว:**
- US: Finnhub news API, NewsAPI.ai, Reuters/Bloomberg RSS
- TH: efinanceThai, Stock2Morrow, Kaohoon (scrape ด้วยความเคารพ robots.txt)
- Social: Twitter/X API v2 (paid), Reddit r/stocks + r/SETtrading

**Macro:**
- FRED API (US economic indicators)
- BOT Statistics API (Thailand)
- Trading Economics API

---

## 5. Project Structure

```
stock-ai-team/
├── CLAUDE.md                       # ไฟล์นี้ (project memory)
├── .claude/
│   ├── agents/                     # subagents ทั้ง 10 ตัว
│   │   ├── orchestrator.md
│   │   ├── screener.md
│   │   ├── fundamental-analyst.md
│   │   ├── technical-analyst.md
│   │   ├── news-sentiment.md
│   │   ├── macro-economic.md
│   │   ├── bull-researcher.md
│   │   ├── bear-researcher.md
│   │   ├── risk-manager.md
│   │   ├── portfolio-monitor.md
│   │   └── report-writer.md
│   └── commands/                   # slash commands
│       ├── analyze.md              # /analyze TICKER
│       ├── screen.md               # /screen VALUE|MOMENTUM
│       ├── portfolio.md            # /portfolio health-check
│       └── daily-brief.md          # /daily-brief
├── state/
│   ├── portfolio.json              # holdings ปัจจุบัน
│   ├── watchlist.json              # หุ้นที่ติดตาม
│   └── preferences.json            # user preferences
├── data/
│   ├── cache/                      # API response cache (TTL 24h)
│   └── fundamentals/               # 10-K, 56-1 PDFs
├── reports/                        # output ของ Report Agent
│   └── YYYY-MM-DD/
└── logs/
    └── decisions.jsonl             # immutable decision log
```

---

## 6. Workflow Patterns

**Pattern A — Single Stock Analysis (`/analyze AAPL`):**
```
User → Orchestrator → [parallel: Fundamental + Technical + News + Macro]
     → [Bull vs Bear debate 3 rounds] → Trader → Risk Manager → Report
```

**Pattern B — Daily Screen (`/screen value`):**
```
User → Orchestrator → Screener (filter universe)
     → top 10 candidates → Pattern A สำหรับแต่ละตัว
     → Ranked report
```

**Pattern C — Portfolio Health (`/portfolio`):**
```
User → Orchestrator → Portfolio Monitor (อ่าน state/portfolio.json)
     → ตรวจ drawdown, sector concentration, upcoming earnings
     → ถ้าพบ red flag → trigger Pattern A สำหรับหุ้นนั้น
```

**Pattern D — Daily Brief (`/daily-brief`):**
```
Scheduler 8:00 → Orchestrator → Macro Agent + News Agent (overnight)
              → Portfolio Monitor → Report Writer → ส่ง LINE
```

---

## 7. Output Standard

ทุก subagent ต้องคืน output เป็น **JSON ที่ valid** (schema ใน `schemas/` หรือใน prompt ของตัวเอง):

```json
{
  "agent": "fundamental-analyst",
  "ticker": "AAPL",
  "timestamp": "2026-05-25T10:30:00+07:00",
  "confidence": 0.85,
  "data_freshness": "2026-05-25",
  "result": { ... },
  "sources": [
    {"type": "10-K", "url": "...", "page": 45},
    {"type": "news", "url": "...", "publisher": "Reuters"}
  ],
  "limitations": ["10-Q ล่าสุดยังไม่ release"]
}
```

ห้ามคืน prose เปล่า ๆ — orchestrator ต้องการ structured data เพื่อสังเคราะห์

---

## 8. Memory & State

- **Long-term knowledge:** ไฟล์นี้ (CLAUDE.md) + ไฟล์ใน `data/fundamentals/`
- **Session state:** `state/*.json` (อัปเดตทุก decision)
- **Decision log:** `logs/decisions.jsonl` (append-only, ห้ามแก้)
- **Cache:** `data/cache/` (TTL 24h สำหรับ fundamentals, 5 นาทีสำหรับ quotes)

ทุก subagent อ่าน CLAUDE.md อัตโนมัติ; ไม่ต้อง repeat กฎเหล่านี้ใน subagent file

---

## 9. Cost Discipline

- **Token budget:** ≤ 200K tokens ต่อ `/analyze` request
- **Model tiers:**
  - Heavy reasoning (debate, decision): Claude Opus 4 หรือ Sonnet 4.5
  - Data extraction, summarization: Claude Haiku 4.5 หรือ GPT-4o-mini
  - Default ถ้าไม่ระบุ: Sonnet (balanced)
- **Cache aggressively:** fundamentals 24h, news 1h, quotes 5 นาที
- **Stop loss สำหรับ agent loops:** max 5 rounds debate, max 3 retries per API call

---

## 10. Common Failure Modes (เรียนรู้จากของจริง)

- **LLM แต่งตัวเลข** → บังคับ structured output + ทุก number ต้อง quote source
- **News อ้างเหตุการณ์ที่ไม่เคยเกิด** → ใช้ news API ที่มี timestamp + url; ห้าม agent สร้าง news จาก memory
- **Debate ไม่จบ** → hard limit 3 rounds + force synthesis
- **Risk Manager โดน trader override** → Risk เป็น veto layer; trader resubmit ได้แต่ Risk ตัดสินสุดท้าย
- **Recency bias ของ technical** → บังคับใช้ 200-day SMA เป็น context ทุกครั้ง
- **Position size บวมเพราะ FOMO** → fixed-fractional 1-2% risk per trade; Kelly fraction = 0.5

---

## 11. Tools per Agent (สรุป)

| Agent | Read | Write | Bash | WebFetch | WebSearch | MCP |
|---|---|---|---|---|---|---|
| orchestrator | ✓ | ✓ | ✓ | ✓ | ✓ | all |
| screener | ✓ | ✓ | ✓ | ✓ | — | alphavantage, finnhub |
| fundamental-analyst | ✓ | ✓ | ✓ | ✓ | ✓ | edgartools, alphavantage |
| technical-analyst | ✓ | ✓ | ✓ | — | — | alphavantage |
| news-sentiment | ✓ | ✓ | — | ✓ | ✓ | finnhub-news |
| macro-economic | ✓ | ✓ | ✓ | ✓ | ✓ | fred, trading-economics |
| bull-researcher | ✓ | ✓ | — | — | — | — |
| bear-researcher | ✓ | ✓ | — | — | — | — |
| risk-manager | ✓ | ✓ | ✓ | — | — | — |
| portfolio-monitor | ✓ | ✓ | ✓ | — | — | broker-mcp (read-only) |
| report-writer | ✓ | ✓ | ✓ | — | — | line-bot, telegram |

---

## 12. Disclaimer (อ่านทุก session)

**ระบบนี้เป็น decision-support tool ไม่ใช่ financial advisor**

- ผลตอบแทนในอดีตไม่ได้รับประกันผลตอบแทนในอนาคต
- AI hallucinate ได้แม้มี grounding — ผู้ใช้ต้อง verify ก่อน execute trade เสมอ
- ผู้ใช้รับผิดชอบผลการตัดสินใจลงทุนทั้งหมด
- ระบบไม่ได้รับใบอนุญาตจาก ก.ล.ต. — ห้ามใช้ให้คำแนะนำผู้อื่นเชิงพาณิชย์
