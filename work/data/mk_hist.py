#!/usr/bin/env python3
"""Build 'Seat history Yunnan.xlsx' from seat_history.csv (long format)."""
import csv, os
from collections import OrderedDict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.formatting.rule import CellIsRule, FormulaRule

D = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(D, "seat_history.csv"), encoding="utf-8")))
snaps = sorted({r["snap_thai"] for r in rows})
ROUTES = OrderedDict([("KMMLHM", ("คุนหมิง → ลี่เจียง", ["C86", "C454"])),
                      ("LHMEUM", ("ลี่เจียง → แชงกรีล่า", ["C441", "C989", "C985", "C987"])),
                      ("EUMLHM", ("แชงกรีล่า → ลี่เจียง", ["C88", "C442", "C374", "C988"])),
                      ("LHMKMM", ("ลี่เจียง → คุนหมิง", ["C396", "C644", "C640", "C456"]))])
KEY = {"C86", "C441", "C88", "C396"}
data = {(r["snap_thai"], r["route"], int(r["travel_day"]), r["train"]): (r["first"], r["second"]) for r in rows}

def score(v):
    """Rank of a cell value: N=0, number=n, Y=1000. None if unknown (ERR/NA/empty)."""
    if v in ("", "ERR", "NA"):
        return None
    best = None
    for part in v.split("/"):
        part = part.rstrip("x")
        if part in ("N", "-"):
            sc = 0
        elif part == "Y":
            sc = 1000
        elif part.isdigit():
            sc = int(part)
        else:
            continue
        best = sc if best is None else max(best, sc)
    return best


def change(prev, cur):
    a, b = score(prev), score(cur)
    if a is None or b is None or a == b:
        return 0
    return 1 if b > a else -1


F = "Arial"
hdr = PatternFill("solid", fgColor="1F4E78"); keyf = PatternFill("solid", fgColor="FFF2CC")
thin = Side(style="thin", color="BFBFBF"); bd = Border(left=thin, right=thin, top=thin, bottom=thin)
wb = Workbook()

ws0 = wb.active; ws0.title = "อ่านก่อน"
notes = ["ประวัติที่นั่งว่าง ทริปยูนนาน (วันเดินทาง 10-23 ธ.ค. 2026)",
         "เก็บจาก 12306 (queryG) ทุกวัน 10:00, 15:00, 17:00 เวลาไทย เริ่ม 9 ธ.ค. 18:49 (12306 ไม่เก็บประวัติ จึงย้อนหลังก่อนหน้านั้นไม่ได้)",
         "ค่าในช่อง: Y = มีตั๋ว (12306 ไม่บอกจำนวนเมื่อมาก), ตัวเลข = ที่นั่งที่เหลือ, N = หมด, - = ว่าง/ไม่ขาย, NA = ไม่พบเที่ยวนั้น, ERR = เรียกข้อมูลไม่สำเร็จ, x ต่อท้าย = ยังไม่เปิดขาย",
         "เที่ยวที่ใช้จริง (แถบสีเหลือง): C86, C441, C88, C396 (ที่เหลือคือเที่ยวสำรองที่อยู่ในสคริปต์)",
         "ช่องสีเขียวเข้มมี ▲ = ตั๋วเพิ่มขึ้นจากรอบก่อน (หมด→มี หรือจำนวนเพิ่ม), ตัวอักษรแดง = ตั๋วลด ดูรายการรวมที่ชีต 'ตั๋วเพิ่ม-ลด'",
         "คอลัมน์ 'จำนวนครั้งที่เปลี่ยน' นับจำนวนครั้งที่ค่าชั้น 1 ต่างจากรอบก่อนหน้า (แสดงเฉพาะชั้น 1 ตามที่ผู้ใช้สั่ง ข้อมูลดิบ CSV ยังเก็บชั้น 2 ไว้)",
         "ข้อมูลดิบ: seat_history.csv (รอบ 10:00/15:00/17:00), ticket_events.csv (ทุกการเปลี่ยนแปลงที่ตัวเฝ้าจับได้ทุก 5 นาที)"]
for i, t in enumerate(notes, 1):
    c = ws0.cell(i, 1, t); c.font = Font(name=F, bold=(i == 1), size=12 if i == 1 else 10)
ws0.column_dimensions["A"].width = 130

for rk, (title, trains) in ROUTES.items():
    ws = wb.create_sheet(rk)
    n = len(snaps)
    ws["A1"] = f"{title} ({rk})  เฉพาะชั้น 1 (First class) ตามรอบเก็บข้อมูล"; ws["A1"].font = Font(name=F, bold=True, size=12)
    h = ["วันเดินทาง (ธ.ค.)", "เที่ยว"]
    c1 = 3; c2 = c1 + n + 1
    for blk, c0, name in (("first", c1, "ชั้น 1"), ("second", c2, "ชั้น 2")):
        pass
    ws.cell(3, 1, "วันเดินทาง (ธ.ค.)"); ws.cell(3, 2, "เที่ยว")
    for j, s in enumerate(snaps):
        ws.cell(2, c1 + j, "ชั้น 1 (First class)" if j == 0 else None); ws.cell(3, c1 + j, s[5:])
    if n > 1:
        ws.cell(3, c1 + n, "จำนวนครั้งที่เปลี่ยน")
    last_col = c2 + n + (0 if n == 1 else 0)
    r = 4
    for d in range(10, 24):
        for tn in trains:
            ws.cell(r, 1, d); ws.cell(r, 2, tn)
            for j, s in enumerate(snaps):
                f, sc = data.get((s, rk, d, tn), ("", ""))
                ws.cell(r, c1 + j, f)
            if n > 1:
                a, b = L(c1), L(c1 + n - 1)
                a2, b2 = L(c1 + 1), L(c1 + n - 1)
                a1e = L(c1 + n - 2)
                ws.cell(r, c1 + n, f"=SUMPRODUCT(--({L(c1)}{r}:{L(c1+n-2)}{r}<>{L(c1+1)}{r}:{L(c1+n-1)}{r}))")
            r += 1
    end = r - 1
    for row in ws.iter_rows(min_row=2, max_row=end, min_col=1, max_col=c1 + n + (1 if n > 1 else 0) - 1):
        for c in row:
            c.font = Font(name=F, size=10); c.alignment = Alignment(horizontal="center", vertical="center")
            if c.row >= 3: c.border = bd
    for c in ws[3]:
        if c.value is not None:
            c.font = Font(name=F, bold=True, color="FFFFFF", size=10); c.fill = hdr
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[3].height = 34
    for rr in range(4, end + 1):
        if ws.cell(rr, 2).value in KEY:
            for cc in (1, 2): ws.cell(rr, cc).fill = keyf
    UP = PatternFill("solid", fgColor="00B050"); DOWN_FONT = Font(name=F, size=10, color="C00000")
    rr = 4
    for d in range(10, 24):
        for tn in trains:
            for base in (c1,):
                for j in range(1, n):
                    cur = ws.cell(rr, base + j)
                    k = 0 if base == c1 else 1
                    ch = change(data.get((snaps[j - 1], rk, d, tn), ("", ""))[k], data.get((snaps[j], rk, d, tn), ("", ""))[k])
                    if ch > 0:
                        cur.fill = UP; cur.font = Font(name=F, size=11, bold=True, color="FFFFFF")
                        cur.number_format = '"▲ "@'
                    elif ch < 0:
                        cur.font = DOWN_FONT
            rr += 1
    rng1 = f"{L(c1)}4:{L(c1+n-1)}{end}"
    for rng in (rng1,):
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"N"'], fill=PatternFill("solid", bgColor="F8CBAD")))
        ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"Y"'], fill=PatternFill("solid", bgColor="C6E0B4")))
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f"AND(ISNUMBER(VALUE({rng.split(':')[0]})),LEN({rng.split(':')[0]})>0)"], fill=PatternFill("solid", bgColor="FFE699")))
    ws.column_dimensions["A"].width = 16; ws.column_dimensions["B"].width = 9
    for cc in range(3, c1 + n + 2):
        ws.column_dimensions[L(cc)].width = 14
    ws.freeze_panes = "C4"

# --- change log sheet: every increase / decrease between consecutive snapshots ---
wl = wb.create_sheet("ตั๋วเพิ่ม-ลด", 1)
wl["A1"] = "รายการเปลี่ยนแปลงทุกครั้ง (ใหม่สุดอยู่บน) เขียว = ตั๋วเพิ่ม, แดง = ตั๋วลด, แถวเหลือง = เที่ยวที่ใช้จริง"
wl["A1"].font = Font(name=F, bold=True, size=12)
heads = ["เวลาที่พบ", "เส้นทาง", "วันเดินทาง (ธ.ค.)", "เที่ยว", "ชั้น", "ก่อนหน้า", "ตอนนี้", "ผล"]
for i, h in enumerate(heads, 1):
    c = wl.cell(3, i, h); c.font = Font(name=F, bold=True, color="FFFFFF", size=10); c.fill = hdr
    c.alignment = Alignment(horizontal="center", vertical="center")
events = []
for j in range(1, len(snaps)):
    for rk, (title, trains) in ROUTES.items():
        for d in range(10, 24):
            for tn in trains:
                for k, cname in ((0, "ชั้น 1"),):
                    a = data.get((snaps[j - 1], rk, d, tn), ("", ""))[k]; b = data.get((snaps[j], rk, d, tn), ("", ""))[k]
                    ch = change(a, b)
                    if ch:
                        events.append((snaps[j], rk, d, tn, cname, a, b, "ตั๋วเพิ่ม ▲" if ch > 0 else "ตั๋วลด ▼", ch))
events.sort(key=lambda e: (e[0], e[8] > 0), reverse=True)
r = 4
for e in events:
    for i, v in enumerate(e[:8], 1):
        c = wl.cell(r, i, v); c.font = Font(name=F, size=10); c.alignment = Alignment(horizontal="center"); c.border = bd
    up = e[8] > 0
    wl.cell(r, 8).font = Font(name=F, size=10, bold=True, color="FFFFFF" if up else "C00000")
    if up: wl.cell(r, 8).fill = PatternFill("solid", fgColor="00B050")
    if e[3] in KEY:
        for i in range(1, 8): wl.cell(r, i).fill = keyf
    r += 1
if not events:
    wl.cell(4, 1, "ยังไม่มีรอบเปรียบเทียบ (มี 1 รอบ)").font = Font(name=F, size=10)
for col, w in zip("ABCDEFGH", (18, 12, 18, 9, 9, 12, 12, 14)):
    wl.column_dimensions[col].width = w
wl.freeze_panes = "A4"

# --- 5-minute watcher events (ticket_events.csv): every change with its exact time ---
we = wb.create_sheet("ความเคลื่อนไหวรายนาที", 2)
we["A1"] = "ทุกการเปลี่ยนแปลงชั้น 1 ที่ตัวเฝ้าจับได้ (เช็กทุก 5 นาที, ใหม่สุดอยู่บน) เขียว = ตั๋วเพิ่ม, แดง = ตั๋วลด, แถวเหลือง = เที่ยวที่ใช้จริง"
we["A1"].font = Font(name=F, bold=True, size=12)
for i, h in enumerate(["เวลา (ไทย)", "เส้นทาง", "วันเดินทาง (ธ.ค.)", "เที่ยว", "ก่อนหน้า", "ตอนนี้", "ผล"], 1):
    c = we.cell(3, i, h); c.font = Font(name=F, bold=True, color="FFFFFF", size=10); c.fill = hdr
    c.alignment = Alignment(horizontal="center", vertical="center")
evp = os.path.join(D, "ticket_events.csv")
evs = list(csv.DictReader(open(evp, encoding="utf-8"))) if os.path.exists(evp) else []
evs.sort(key=lambda e: e["time_thai"], reverse=True)
r = 4
for e in evs:
    up = e["direction"] == "up"
    vals = [e["time_thai"], e["route"], int(e["travel_day"]), e["train"], e["from"], e["to"], "ตั๋วเพิ่ม ▲" if up else "ตั๋วลด ▼"]
    for i, v in enumerate(vals, 1):
        c = we.cell(r, i, v); c.font = Font(name=F, size=10); c.alignment = Alignment(horizontal="center"); c.border = bd
        if e["train"] in KEY and i < 7: c.fill = keyf
    we.cell(r, 7).font = Font(name=F, size=10, bold=True, color="FFFFFF" if up else "C00000")
    if up: we.cell(r, 7).fill = PatternFill("solid", fgColor="00B050")
    r += 1
if not evs:
    we.cell(4, 1, "ยังไม่พบการเปลี่ยนแปลง (ตัวเฝ้าเริ่ม 9 ธ.ค. 19:04)").font = Font(name=F, size=10)
for col, w in zip("ABCDEFG", (18, 12, 18, 9, 12, 12, 14)):
    we.column_dimensions[col].width = w
we.freeze_panes = "A4"

out = os.path.join(D, "Seat history Yunnan.xlsx")
wb.save(out); print("saved", out, "snapshots", len(snaps))
