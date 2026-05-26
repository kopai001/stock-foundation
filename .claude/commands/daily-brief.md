---
description: "Daily morning brief — macro overnight + portfolio status + watchlist alerts + ส่ง LINE"
argument-hint: ""
---

สร้าง daily brief สำหรับเช้านี้ — ใช้สำหรับ scheduled run 08:00

ดำเนินการตาม Workflow Pattern D:

1. **Macro context (overnight):**
   เรียก **macro-economic** agent โดยเน้น:
   - Movement ของ US markets เมื่อคืน (S&P, NASDAQ close)
   - Asia open snapshot
   - DXY, US10Y, VIX overnight
   - Key Asia/EU news ที่จะ affect ตลาดวันนี้

2. **Portfolio health:**
   เรียก **portfolio-monitor** mode=snapshot
   - ตรวจ stop-loss breaches (ของหุ้น US ที่ปิดเมื่อคืน)
   - หุ้นที่จะมี earnings ใน 3 วันข้างหน้า
   - หุ้นที่จะ ex-dividend สัปดาห์นี้

3. **Watchlist alerts:**
   - โหลด `state/watchlist.json`
   - สำหรับแต่ละตัวใน watchlist: ดึงราคา → check ว่าทะลุ entry trigger หรือไม่
   - ถ้ามีตัวที่ trigger → เรียก `/analyze` แบบ quick (skip debate, ใช้ analyst reports เท่านั้น) เพื่อ confirm setup

4. **Calendar:**
   - Earnings ของ holdings + watchlist ใน 7 วันข้างหน้า
   - Macro events (FOMC, MPC, CPI release) วันนี้/พรุ่งนี้

5. **Synthesize:**
   เรียก **report-writer** สร้าง brief:

   ```markdown
   # 🌅 Daily Brief — $(date +"%d %B %Y")

   ## 🌐 Overnight Snapshot
   - S&P 500: ... (±X.X%)
   - NASDAQ: ...
   - DXY: ... | US10Y: ... | VIX: ...
   - Top mover: ...

   ## 💼 พอร์ต (มูลค่า + P&L YTD)
   - ... (จาก portfolio-monitor)

   ## 🚨 Alerts วันนี้
   - ... (เฉพาะ CRITICAL + WARNING)

   ## 👀 Watchlist Triggers
   - SOMTOP: ทะลุ resistance ฿15.5 ✅ → พิจารณา BUY
   - NVDA: ใกล้ support $145 → wait for bounce

   ## 📅 Calendar
   - วันนี้ 20:30: US CPI release
   - พรุ่งนี้: AAPL earnings
   - ...

   ## 🎯 Action Items วันนี้
   1. ...
   2. ...
   ```

6. **ส่ง LINE** ผ่าน MCP server (ถ้าตั้งค่าแล้ว) — เนื้อหาย่อ 800 ตัวอักษร

7. บันทึก file: `reports/$(date +%Y-%m-%d)/daily_brief_$(date +%Y-%m-%d).md`

## Cron Setup (Reference)

เพื่อให้รันอัตโนมัติทุกเช้า สามารถตั้ง cron:
```bash
# 08:00 ทุกวันจันทร์-ศุกร์
0 8 * * 1-5 cd ~/stock-ai-team && claude --no-interactive "/daily-brief"
```

หรือใช้ n8n workflow trigger
