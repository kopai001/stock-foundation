---
description: "ตรวจสุขภาพพอร์ตปัจจุบัน — P&L, drawdown, sector concentration, alerts"
argument-hint: "[mode: snapshot|full]"
---

ผู้ใช้ขอตรวจพอร์ต — mode: **${1:-snapshot}**

ดำเนินการตาม Workflow Pattern C:

1. เรียก **portfolio-monitor** agent พร้อม payload:
   ```json
   {
     "mode": "${1:-snapshot}",
     "as_of_date": "$(date +%Y-%m-%d)",
     "alert_thresholds": "from CLAUDE.md"
   }
   ```

2. รับ output → ตรวจ alerts:
   - ถ้ามี CRITICAL alert → trigger `/analyze` สำหรับหุ้นนั้นทันที (re-evaluate)
   - ถ้ามี WARNING alert → รวมใน report

3. ถ้า mode = "full":
   - เรียก **macro-economic** agent เพื่อ context regime ปัจจุบัน
   - ประเมินว่า portfolio ปัจจุบันเหมาะกับ regime หรือไม่
   - แนะนำ rebalance ถ้าจำเป็น

4. เรียก **report-writer** สร้างรายงาน:
   - File: `reports/$(date +%Y-%m-%d)/portfolio_$(date +%Y-%m-%d).md`
   - แสดง:
     - Portfolio summary card (มูลค่า, P&L, drawdown)
     - ตาราง positions ทั้งหมด พร้อม distance to stop/target
     - Sector allocation chart (ASCII bar หรือ matplotlib)
     - Alerts list
     - Recommended actions

ตอบผู้ใช้เป็นภาษาไทย:
- บรรทัด 1-3: สรุปมูลค่า, P&L YTD, drawdown
- บรรทัด 4-7: alerts สำคัญ (ถ้ามี)
- บรรทัด 8: link ไป file รายงานเต็ม
