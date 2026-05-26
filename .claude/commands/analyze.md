---
description: "วิเคราะห์หุ้นเดี่ยวแบบเต็มทีม — Fundamental + Technical + News + Macro + Debate + Risk + Report"
argument-hint: "[TICKER] [horizon: swing|value]"
---

ผู้ใช้ขอวิเคราะห์หุ้น: **$1**
กรอบเวลา: **${2:-hybrid}**

ดำเนินการตาม Workflow Pattern A ใน CLAUDE.md:

1. เรียก **orchestrator** agent พร้อม payload:
   ```json
   {
     "intent": "single_stock_analysis",
     "ticker": "$1",
     "horizon": "${2:-hybrid}",
     "request_user_confirmation": true
   }
   ```

2. Orchestrator ต้อง dispatch ตามลำดับนี้:
   - **Parallel batch 1** (รันพร้อมกัน): `fundamental-analyst`, `technical-analyst`, `news-sentiment`, `macro-economic`
   - **Sequential batch 2** (หลังจาก batch 1 เสร็จ): `bull-researcher` round 1
   - **Sequential batch 3**: `bear-researcher` round 1
   - **Sequential batch 4**: `bull-researcher` round 2 (rebuttal)
   - **Sequential batch 5**: `bear-researcher` round 2 (rebuttal)
   - **Sequential batch 6**: `bull-researcher` round 3 (final case)
   - **Sequential batch 7**: `bear-researcher` round 3 (final case)
   - **Sequential batch 8**: Orchestrator synthesize → propose action
   - **Sequential batch 9**: `risk-manager` (veto layer)
   - **Sequential batch 10**: `report-writer` (สร้าง report + ส่งสัญญาณ)

3. ผลลัพธ์: รายงานใน `reports/$(date +%Y-%m-%d)/$1_$(date +%Y-%m-%d).md` + LINE notification

4. ถ้า Risk Manager REJECT → แสดงเหตุผลและไม่ส่ง signal; บันทึก rejection ลง logs

ตอบผู้ใช้เป็นภาษาไทย แบบสรุป (5 บรรทัดแรก) แล้วชี้ไป file รายงานเต็ม
