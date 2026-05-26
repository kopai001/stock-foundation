# Stock AI Team 📊🤖

ทีม AI agents สำหรับวิเคราะห์และลงทุนหุ้นไทย (SET) + สหรัฐ (US) สไตล์ Value + Swing
สร้างบน Claude Code subagents + slash commands

---

## 🎯 ทีมประกอบด้วยใคร

```
                    User Query
                        ↓
              ┌─── ORCHESTRATOR ───┐    (lead, Claude Opus)
              │   วางแผน + แจกงาน  │
              └────────┬───────────┘
                       │
        ┌──────────────┼──────────────┐
        ↓              ↓              ↓
   [Analysts]    [Researchers]    [Risk + Report]
        │              │              │
   ┌────┴────┐    ┌────┴────┐    ┌────┴─────┐
   │SCREENER │    │BULL     │    │RISK MGR  │  (veto power)
   │FUNDMTL  │    │BEAR     │    │PORTFOLIO │
   │TECHNCL  │    │ (debate)│    │MONITOR   │
   │SENT/NEWS│    └─────────┘    │REPORT    │
   │MACRO    │                   │WRITER    │
   └─────────┘                   └──────────┘
```

**11 subagents:** orchestrator, screener, fundamental-analyst, technical-analyst, news-sentiment, macro-economic, bull-researcher, bear-researcher, risk-manager, portfolio-monitor, report-writer

---

## 🚀 Quick Start

### 1) ติดตั้ง Claude Code

```bash
npm install -g @anthropic-ai/claude-code
```

ดู doc ล่าสุดที่ https://docs.claude.com/en/docs/claude-code/overview

### 2) Clone หรือ download โปรเจ็กต์นี้

```bash
git clone <your-repo> stock-ai-team
cd stock-ai-team
```

### 3) แก้ไข state ของตัวเอง

- `state/portfolio.json` — ใส่หุ้นที่ถือจริง
- `state/watchlist.json` — หุ้นที่ติดตาม
- `state/preferences.json` — เปิด/ปิด channel แจ้งเตือน

### 4) ตั้งค่า API keys (ใน `.env` หรือ shell)

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
export ALPHA_VANTAGE_KEY="..."
export FINNHUB_KEY="..."
export SETTRADE_APP_ID="..."
export SETTRADE_APP_SECRET="..."

# Optional
export TELEGRAM_BOT_TOKEN="..."
export LINE_CHANNEL_TOKEN="..."
```

### 5) เริ่มใช้งาน

เปิด Claude Code ใน folder นี้:
```bash
claude
```

ลองคำสั่ง:
```
/analyze AAPL swing
/screen value SET
/portfolio full
/daily-brief
```

หรือถามภาษาธรรมชาติ:
> "ช่วยวิเคราะห์ PTT หน่อย ระยะกลาง"
> "หาหุ้นไทยที่ value ดี ๆ ให้หน่อย"
> "พอร์ตเป็นยังไงบ้าง"

---

## 📁 โครงสร้างโปรเจ็กต์

```
stock-ai-team/
├── CLAUDE.md                  # 🧠 Project memory — ทุก agent อ่านอัตโนมัติ
├── README.md                  # 📖 ไฟล์นี้
├── .claude/
│   ├── agents/                # 🤖 Subagent definitions (11 ตัว)
│   └── commands/              # ⌨️  Slash commands (4 ตัว)
├── state/
│   ├── portfolio.json         # 💼 Holdings ปัจจุบัน
│   ├── watchlist.json         # 👀 Watchlist
│   └── preferences.json       # ⚙️  Settings
├── data/
│   ├── cache/                 # 💾 API cache (TTL 24h)
│   └── fundamentals/          # 📄 10-K, 56-1 PDFs
├── reports/                   # 📊 Output ของ Report Agent
│   └── YYYY-MM-DD/
└── logs/
    ├── decisions.jsonl        # 📝 Decision log (append-only)
    └── alerts.jsonl           # 🚨 Alert history
```

---

## 🔄 Workflow Patterns

### Pattern A: วิเคราะห์หุ้นเดี่ยว (`/analyze AAPL`)

```
User → Orchestrator
    ↓ (parallel)
    ├─→ Fundamental Analyst
    ├─→ Technical Analyst
    ├─→ News & Sentiment
    └─→ Macro Economic
            ↓
    Bull Researcher ⇄ Bear Researcher  (3 rounds)
            ↓
    Trader (Orchestrator synthesize)
            ↓
    Risk Manager  (VETO point)
            ↓
    Report Writer → LINE/file/log
```

### Pattern B: คัดกรองหุ้น (`/screen value`)

```
Macro Agent (regime) → Screener (filter universe)
    → top 10-15 candidates
    → batch /analyze on top 5
    → Ranked report
```

### Pattern C: ตรวจพอร์ต (`/portfolio`)

```
Portfolio Monitor → check alerts → trigger /analyze ถ้าจำเป็น
    → Report (สถานะ + actions แนะนำ)
```

### Pattern D: Daily Brief (`/daily-brief`)

```
Macro (overnight) + Portfolio Monitor + Watchlist scan
    → Report + ส่ง LINE
```

---

## 🛡️ Hard Rules ที่ระบบเคารพ

จาก `CLAUDE.md`:

1. **ไม่ตัดสินใจซื้อขายโดย agent เดียว** — ต้องผ่าน Fundamental + Technical + Risk Manager
2. **ไม่ hallucinate ตัวเลข** — ทุก number ต้อง trace กลับ source
3. **ทุกคำแนะนำมี confidence + risks**
4. **Risk Manager veto power** — Trader override ไม่ได้
5. **Position limits** — max 8% single, 25% sector, 20% drawdown stop
6. **ขอบเขตทางกฎหมาย** — personal use only; ห้าม publish คำแนะนำเชิงพาณิชย์โดยไม่มีใบอนุญาต ก.ล.ต.

---

## 💰 Cost Estimate

ตาม Anthropic engineering blog: multi-agent ใช้ token ~15× single-agent

| Action | Estimated Tokens | Est. Cost (Claude Sonnet 4) |
|---|---|---|
| `/analyze AAPL` (เต็มทีม) | 80K - 150K | $0.40 - $0.75 |
| `/screen` (5 ตัว) | 400K - 600K | $2.00 - $3.00 |
| `/portfolio` snapshot | 20K - 40K | $0.10 - $0.20 |
| `/daily-brief` | 50K - 80K | $0.25 - $0.40 |

**Budget แนะนำ:** $150-300/เดือนสำหรับ retail trader ที่รัน ~3 analyses/วัน + daily brief

ลดต้นทุนได้โดย:
- ใช้ Haiku สำหรับ data extraction agents (screener, sentiment)
- เปิด aggressive caching (cache fundamentals 24h)
- ใช้ batch analyses

---

## ⚠️ Caveats สำคัญ

1. **ไม่ใช่ financial advisor** — ระบบเป็น decision support tool
2. **AI hallucinate ได้** — ทุก signal ต้อง human verify ก่อน execute
3. **Past performance ≠ future** — backtest ดีไม่ได้รับประกัน live
4. **ข้อมูลหุ้นไทยจำกัด** — fundamentals delayed, news APIs น้อยกว่า US
5. **กฎหมาย** — ใช้ส่วนตัวได้ แต่ commercialize ต้องขอใบอนุญาตที่ปรึกษาการลงทุนจาก ก.ล.ต. (ทุน 1M+, IP license)

---

## 🔧 Customization Guide

### เพิ่ม subagent ใหม่

สร้างไฟล์ `.claude/agents/<name>.md` พร้อม YAML frontmatter:

```markdown
---
name: my-new-agent
description: "เมื่อไหร่ที่ควรเรียก agent นี้ — เขียนเป็น routing rule"
tools: Read, Write, Bash
model: sonnet
---

# Role: ...
## When Invoked
## Workflow
## Output Schema
## Constraints
```

### ปรับ style mix

แก้ใน `CLAUDE.md §3`:
```
final_score = 0.6 × value_score + 0.4 × momentum_score
```
เปลี่ยนน้ำหนักได้ตามต้องการ

### เพิ่ม data provider

แก้ `state/preferences.json` field `data_providers` + เพิ่ม MCP server ใน `.claude/mcp.json`

---

## 📚 อ้างอิง (Research)

- TradingAgents (UCLA/MIT) — arXiv 2412.20138
- Anthropic Multi-Agent Research System — anthropic.com/engineering/multi-agent-research-system
- FinAgent (KDD 2024) — arXiv 2402.18485
- FinRobot (AI4Finance) — arXiv 2405.14767
- ประกาศ ก.ล.ต. กธ. 1/2560, ทธ. 20/2560
- ธปท. (ร่าง) แนวนโยบาย AI สำหรับผู้ให้บริการทางการเงิน (มิ.ย. 2025)
- ETDA GenAI Governance Guideline (ต.ค. 2024)

---

## 📜 License

MIT — ใช้/ดัดแปลงได้ตามต้องการสำหรับการใช้ส่วนตัว

**Disclaimer:** การลงทุนมีความเสี่ยง ผู้ลงทุนควรศึกษาข้อมูลก่อนตัดสินใจลงทุน เครื่องมือนี้เป็น decision support ไม่ใช่ financial advice
