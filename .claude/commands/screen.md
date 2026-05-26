---
description: "คัดกรองหุ้นจาก SET + US universe ตาม style ที่ระบุ (value / momentum / hybrid)"
argument-hint: "[style: value|momentum|hybrid] [market: SET|US|both]"
---

ผู้ใช้ขอคัดกรองหุ้น
- Style: **${1:-hybrid}**
- Market: **${2:-both}**

ดำเนินการตาม Workflow Pattern B:

1. โหลด `state/portfolio.json` เพื่อทราบ holdings ปัจจุบัน (กันเลือกซ้ำ)

2. โหลด `state/watchlist.json` (รวมเป็น input optional)

3. เรียก **macro-economic** agent ก่อน เพื่อทราบ regime + sector tilts ปัจจุบัน

4. เรียก **screener** agent พร้อม payload:
   ```json
   {
     "style": "${1:-hybrid}",
     "market": ["SET", "US"],  // หรือตาม $2
     "sector_tilt": "<จาก macro agent>",
     "max_results": 15,
     "exclude": "<tickers in portfolio.json>"
   }
   ```

5. รับ shortlist 10-15 ตัว → **สำหรับ top 5 ตัว** เรียก `/analyze [TICKER]` แบบ batch (รันขนานได้สูงสุด 5 ตัวพร้อมกัน ตาม Claude Code parallel limit)

6. รวมผลเป็นตารางสรุป:
   - Ranked by final_score
   - แสดง action recommendation
   - แสดง R:R และ allocation suggested

7. เรียก **report-writer** สร้าง screen report:
   - File: `reports/$(date +%Y-%m-%d)/screen_${1:-hybrid}_$(date +%Y-%m-%d).md`
   - LINE summary: top 3 picks เท่านั้น (ไม่ยาวเกินไป)

ตอบผู้ใช้เป็นภาษาไทย แสดงตาราง top 5 พร้อม link ไป file รายงานเต็ม

หมายเหตุ: ขั้น `/analyze` แบบ batch อาจใช้ tokens เยอะ — เตือนผู้ใช้ก่อนถ้าจะใช้ > 100K tokens
