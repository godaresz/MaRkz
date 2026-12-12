#!/usr/bin/env python3
"""Build /home/claude/out/data/dash/index.html (v2 redesign): live first-class seat page (single self-contained HTML).

Inputs (same folder): latest_state.json {"t": iso_utc, "F": "<rle>"}, ticket_events.csv, seat_history.csv.
Usage: python3 mk_dash.py
"""
import csv, json, os
from datetime import datetime, timedelta, timezone

D = os.path.dirname(os.path.abspath(__file__))
ROUTES = [("KMMLHM", "คุนหมิง → ลี่เจียง", ["C86", "C454"]),
          ("LHMEUM", "ลี่เจียง → แชงกรีล่า", ["C441", "C989", "C985", "C987"]),
          ("EUMLHM", "แชงกรีล่า → ลี่เจียง", ["C88", "C442", "C374", "C988"]),
          ("LHMKMM", "ลี่เจียง → คุนหมิง", ["C396", "C452", "C644", "C640", "C456"])]
KEY = ["C86", "C441", "C88", "C396"]


def unrle(x):
    out = []
    for tok in x.split():
        if "~" in tok:
            v, n = tok.rsplit("~", 1); out += [v] * int(n)
        else:
            out.append(tok)
    return out


def thai(iso):
    return (datetime.fromisoformat(iso.replace("Z", "+00:00")) + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M")


st = json.load(open(os.path.join(D, "latest_state.json")))
F = unrle(st["F"])
assert len(F) == 196, len(F)
grid, i = {}, 0
for rk, _, trains in ROUTES:
    for d in range(10, 24):
        for tn in trains:
            if tn == "C452":
                continue
            grid[f"{rk}|{tn}|{d}"] = F[i]; i += 1

events = []
p = os.path.join(D, "ticket_events.csv")
if os.path.exists(p):
    events = list(csv.DictReader(open(p, encoding="utf-8")))
events.sort(key=lambda e: e["time_thai"], reverse=True)

# first snapshot of the day-0 record, for 'since start' comparison
first = {}
hp = os.path.join(D, "seat_history.csv")
if os.path.exists(hp):
    rows = list(csv.DictReader(open(hp, encoding="utf-8")))
    t0 = min(r["snap_thai"] for r in rows)
    for r in rows:
        if r["snap_thai"] == t0:
            first[f"{r['route']}|{r['train']}|{r['travel_day']}"] = r["first"]
    first_t = t0
else:
    first_t = ""

import subprocess, sys
subprocess.run([sys.executable, os.path.join(D, "mk_lastreal.py")], check=False, capture_output=True)
lastreal = {}
_lp = os.path.join(D, "last_real_before_NA.csv")
if os.path.exists(_lp):
    for r in csv.DictReader(open(_lp, encoding="utf-8")):
        lastreal[f"{r['route']}|{r['train']}|{r['travel_day']}"] = {"v": r["last_real_value"], "t": r["last_real_time_thai"][:16], "n": r["first_seen_NA_thai"][:16]}

# extended tracker (travel days 24-31, as each sale opens)
def _isreal(v):
    return any(p not in ("*x", "ERR", "", "-x") for p in v.split("/"))
ext = {"latest": {}, "opened": {}, "events": [], "seen": 0, "lastT": "", "first": {}, "lastreal": {}}
def _real2(v):
    return any(p not in ("*x", "ERR", "", "-x", "NA", "-") for p in v.split("/"))
_ep = os.path.join(D, "watch_ext.csv")
if os.path.exists(_ep):
    _rows = list(csv.DictReader(open(_ep, encoding="utf-8")))
    _rows.sort(key=lambda r: r["time_thai"])
    _prev = {}
    for r in _rows:
        k = f"{r['route']}|{r['train']}|{r['travel_day']}"; v = r["first"]; t = r["time_thai"][:16]
        if k in _prev and _prev[k] != v and (_isreal(v) or _isreal(_prev[k])):
            ext["events"].append({"t": r["time_thai"][:19], "route": r["route"], "train": r["train"], "day": r["travel_day"], "from": _prev[k], "to": v})
        if _isreal(v) and k not in ext["opened"]:
            ext["opened"][k] = r["time_thai"][:19]
        if _real2(v):
            ext["first"].setdefault(k, v); ext["lastreal"][k] = {"v": v, "t": r["time_thai"][:16]}
        _prev[k] = v; ext["latest"][k] = v; ext["lastT"] = r["time_thai"][:19]
    ext["seen"] = len(_rows)
    ext["events"].sort(key=lambda e: e["t"], reverse=True)
    ext["events"] = ext["events"][:300]

# ---- side tracker C452 (LHMKMM), c452_hist.csv: time_thai,travel_day,first ----
def _c452():
    p = os.path.join(D, "c452_hist.csv")
    if not os.path.exists(p):
        return
    rows = sorted(csv.DictReader(open(p, encoding="utf-8")), key=lambda r: (r["time_thai"], int(r["travel_day"])))
    rk, tn = "LHMKMM", "C452"
    def rank(v):
        v = v.split("/")[0].rstrip("x")
        return 20 if v == "Y" else (int(v) if v.isdigit() else -1)
    prev, fst, lr = {}, {}, {}
    for r in rows:
        d = int(r["travel_day"]); v = r["first"]; k = f"{rk}|{tn}|{d}"; t = r["time_thai"]
        if d <= 23:
            if k in prev and prev[k] != v and "ERR" not in (v, prev[k]):
                events.append({"time_thai": t[:16], "route": rk, "travel_day": str(d), "train": tn, "from": prev[k], "to": v,
                               "direction": "up" if rank(v) > rank(prev[k]) else "down"})
            if v not in ("NA", "ERR", "", "-"):
                lr[k] = (t[:16], v); fst.setdefault(k, v)
            grid[k] = v
            if v == "NA" and k in lr and k not in lastreal:
                lastreal[k] = {"v": lr[k][1], "t": lr[k][0], "n": t[:16]}
            elif v not in ("NA",) and k in lastreal and v != "NA":
                pass
            if v == "ERR" and k in lr:
                lastreal[k] = {"v": lr[k][1], "t": lr[k][0], "n": lastreal.get(k, {}).get("n", "")}
        else:
            if k in prev and prev[k] != v and (_isreal(v) or _isreal(prev[k])):
                ext["events"].append({"t": t[:19], "route": rk, "train": tn, "day": str(d), "from": prev[k], "to": v})
            if _isreal(v) and k not in ext["opened"]:
                ext["opened"][k] = t[:19]
            if _real2(v):
                ext["first"].setdefault(k, v); ext["lastreal"][k] = {"v": v, "t": t[:16]}
            ext["latest"][k] = v; ext["lastT"] = max(ext["lastT"], t[:19])
        prev[k] = v
    for k, v in fst.items():
        first.setdefault(k, v)
_c452()
events.sort(key=lambda e: e["time_thai"], reverse=True)
ext["events"].sort(key=lambda e: e["t"], reverse=True)
# 12306 shows "-x" for listed-but-not-on-sale: show like "*x"
for _kk in ("latest", "first"):
    for _k2, _v2 in list(ext[_kk].items()):
        ext[_kk][_k2] = _v2.replace("-x", "*x")
for _k2, _o in ext["lastreal"].items():
    _o["v"] = _o["v"].replace("-x", "*x")
payload = {"lastreal": lastreal, "updated": thai(st["t"]), "built": (datetime.now(timezone.utc) + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M"),
           "routes": [{"k": rk, "name": nm, "trains": tr} for rk, nm, tr in ROUTES], "key": KEY,
           "ext": ext, "grid": grid, "first": first, "firstT": first_t, "events": events[:200]}

html = r"""<!DOCTYPE html>
<html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#1f4e78">
<title>ตั๋วยูนนาน First class Live</title>
<meta name="claude:search" content="Live seat tracker for first class tickets on Yunnan high-speed trains (Kunming, Lijiang, Shangri-La) for travel dates 10 to 23 December 2026. Shows a colour grid of seats left per train and day, summary cards, and a log of tickets added or removed. Also called a train ticket availability dashboard.">
<style>
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;font-family:"Sarabun","Noto Sans Thai","Leelawadee UI",Tahoma,Arial,sans-serif;line-height:1.45;background:#f4f6f8;color:#1f2937}
header{background:#1f4e78;color:#fff;padding:12px 14px 10px}
h1{margin:0;font-size:17px;line-height:1.3}
.hrow{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:8px}
.age{display:inline-block;padding:5px 12px;border-radius:16px;font-size:13px;font-weight:700;color:#111}
.age.g{background:#10B981}.age.a{background:#F59E0B}.age.r{background:#EF4444}
.sub{font-size:12px;color:#dbe7f3}
.rl{min-height:44px;padding:0 14px;border:1px solid #fff;background:transparent;color:#fff;border-radius:8px;font-weight:700;font-size:13px}
main{padding:10px;max-width:1100px;margin:0 auto}
h2{font-size:15px;margin:18px 0 8px}
.small{font-size:11px;color:#4b5563}
nav.tabs{display:flex;background:#163a5a;position:sticky;top:0;z-index:30;box-shadow:0 2px 4px rgba(0,0,0,.25)}
nav.tabs button{flex:1;min-height:44px;padding:8px 6px;margin:0;border:0;border-bottom:4px solid transparent;border-radius:0;background:transparent;color:#d6e4f2;font-size:13px;font-weight:600;cursor:pointer}
nav.tabs button[aria-selected=true]{color:#fff;border-bottom-color:#ffc000;font-weight:700;background:#1f4e78}
nav.tabs .lf{display:none}
@media(min-width:700px){nav.tabs button{font-size:14px;flex:0 1 auto;padding:8px 22px}nav.tabs .lf{display:inline}nav.tabs .sh{display:none}h1{font-size:19px}}
.pane{display:none}.pane.on{display:block}
button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid #2563EB;outline-offset:2px}
/* legend */
.lgd{background:#fff;border:1px solid #d1d5db;border-radius:8px;padding:6px 10px;margin-bottom:6px}
.lgd summary{cursor:pointer;min-height:36px;display:flex;align-items:center;flex-wrap:wrap;gap:6px;font-size:13px;font-weight:700;list-style:none}
.lgd summary::-webkit-details-marker{display:none}
.lgd summary::before{content:"\25B8";color:#1f4e78}.lgd[open] summary::before{content:"\25BE"}
.chip{display:inline-flex;align-items:center;gap:4px;font-size:12px;font-weight:600;margin:2px 8px 2px 0}
.chip i{display:inline-block;min-width:18px;height:18px;border-radius:4px;border:1px solid rgba(0,0,0,.2);font-style:normal;font-size:10px;line-height:16px;text-align:center;font-weight:700}
.lgb{display:flex;flex-wrap:wrap;margin-top:6px;font-size:13px;color:#374151;padding-bottom:4px}.lgb span{margin-right:12px;margin-bottom:4px}
/* seat colour scale */
.v-Y{background:#cdeccd;color:#14532d}
.v-m{background:#fde68a;color:#78350f}
.v-l{background:#fdba74;color:#7c2d12}
.v-c{background:#c2410c;color:#fff}
.v-N{background:#fecaca;color:#7f1d1d}
.v-NA{background:#f3f4f6;color:#4b5563}
.pl{display:inline-block;padding:1px 9px;border-radius:6px;font-weight:700;font-variant-numeric:tabular-nums}
/* cards */
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:8px}
.card{background:#fff;border-radius:10px;padding:10px;border:1px solid #d1d5db;border-left:5px solid #ffc000}
.card .h{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.bd{display:inline-block;background:#1f4e78;color:#fff;font-weight:700;border-radius:6px;padding:1px 8px;font-size:14px}
.card .n{font-size:15px;font-weight:700;margin:6px 0 2px}.card .n b{font-size:24px;font-variant-numeric:tabular-nums}
.real{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:8px}
.rc{background:#fff;border:2px solid #ffc000;border-radius:10px;padding:10px 12px}
.rc .r1{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.rc .dy{font-size:18px;font-weight:700;color:#1f4e78}
.rc .st{margin-left:auto;padding:2px 10px;border-radius:12px;font-weight:700;font-size:12px}
.st.wait{background:#fff2cc;color:#6b3f00}.st.open{background:#cdeccd;color:#14532d}.st.sold{background:#fecaca;color:#7f1d1d}
.rc .ln{font-size:13px;margin:3px 0}.rc .cd{font-size:12px;color:#4b5563}
.rc .r3{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:6px;flex-wrap:wrap}
.bkb{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border:1px solid #1f4e78;border-radius:8px;color:#1f4e78;text-decoration:none;font-size:13px;font-weight:700;background:#fff}
.bkb:hover{background:#1f4e78;color:#fff}
/* grid tables */
.wb{position:relative}
.wb.mr::after{content:"";position:absolute;top:0;right:1px;bottom:1px;width:22px;background:linear-gradient(to right,rgba(31,78,120,0),rgba(31,78,120,.28));pointer-events:none;border-radius:0 8px 8px 0;z-index:6}
.wrap{overflow:auto;max-height:75vh;background:#fff;border:1px solid #d1d5db;border-radius:8px;-webkit-overflow-scrolling:touch}
table{border-collapse:separate;border-spacing:0;width:100%;font-size:13px}
th,td{border-right:1px solid #e5e7eb;border-bottom:1px solid #e5e7eb;padding:0;text-align:center}
th{background:#1f4e78;color:#fff;position:sticky;top:0;z-index:3;padding:6px 2px;font-size:13px;min-width:42px}
th:first-child{left:0;z-index:5;text-align:left;padding-left:8px;min-width:68px}
td.tr{position:sticky;left:0;z-index:2;background:#fff;text-align:left;padding:4px 6px;white-space:nowrap;box-shadow:2px 0 0 #d1d5db;font-weight:600;color:#4b5563;font-size:12px}
td.tr.key{background:#fff8e1;box-shadow:inset 5px 0 0 #ffc000,2px 0 0 #d1d5db;padding-left:11px;color:#111}
td.tr.key .nm{display:inline-block;background:#1f4e78;color:#fff;border-radius:5px;padding:0 7px;font-size:14px;font-weight:700}
td.tr .tt{display:block;font-size:10px;font-weight:400;color:#4b5563}
td.g{position:relative;font-variant-numeric:tabular-nums;font-weight:700;font-size:14px;height:42px;min-width:42px}
tr.kr td.g{font-size:16px}
tr:not(.kr) td.g{font-size:13px;font-weight:600}
td.g.two{font-size:12px}tr.kr td.g.two{font-size:13px}
td.g a{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:42px;padding:4px 2px;color:inherit;text-decoration:none}
td.g.lk:hover{filter:brightness(.93)}
td.g .pt{display:block;font-size:10px;font-weight:600;line-height:1;margin-top:1px;white-space:nowrap}
td.g.past a{outline:2px dashed #4b5563;outline-offset:-4px}
td.g.up::after,td.g.dn::after{content:"";position:absolute;top:0;right:0;border-left:11px solid transparent}
td.g.up::after{border-top:11px solid #047857}
td.g.dn::after{border-top:11px solid #b91c1c}
td.g.rec a{box-shadow:inset 0 0 0 3px #2563EB}
td.g.rec.rup a{box-shadow:inset 0 0 0 3px #047857}td.g.rec.rdn a{box-shadow:inset 0 0 0 3px #b91c1c}
td.g.past.rec a{outline:none}
td.g.sm{font-size:11px;font-weight:600;padding:2px}
/* log tables */
.wrap.lw{max-height:70vh}
table.lg th,table.lg td{padding:6px 8px;text-align:left}
table.lg th{top:0}
table.lg th:first-child{position:sticky;left:auto}
tr.k td{background:#fff8e1}tr.k td:first-child{box-shadow:inset 4px 0 0 #ffc000}
tr.k td.v-Y{background:#cdeccd}tr.k td.v-m{background:#fde68a}tr.k td.v-l{background:#fdba74}tr.k td.v-c{background:#c2410c}tr.k td.v-N{background:#fecaca}tr.k td.v-NA{background:#f3f4f6}
td.c-a,td.c-b{font-weight:700;text-align:center;font-variant-numeric:tabular-nums}
.chg{font-weight:700}
tr.grp td{background:#dbe7f3;color:#1f4e78;font-weight:700;padding:5px 8px;position:sticky;top:30px}
.tag{display:inline-block;padding:1px 8px;border-radius:10px;font-size:12px;font-weight:700;white-space:nowrap}
.tag.u{background:#047857;color:#fff}.tag.d{background:#b91c1c;color:#fff}
.f{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
button{font:inherit;padding:0 12px;min-height:44px;border:1px solid #1f4e78;background:#fff;color:#1f4e78;border-radius:8px;cursor:pointer;font-size:13px;font-weight:600}
.f button.on{background:#1f4e78;color:#fff}
.more{display:block;width:100%;margin-top:8px}
@media(max-width:600px){
 main{padding:8px}
 td.tr .tt{display:none}
 .wrap.lw{max-height:none;border:0;background:transparent;overflow:visible}
 table.cd,table.cd tbody{display:block;width:100%}
 table.cd tr:first-child:not(.grp):not(.emp){display:none}
 table.cd tr{display:grid;grid-template-columns:54px auto auto 1fr auto;grid-template-areas:"tr rt rt rt d" "a b g . t" "x x x x x";gap:3px 6px;align-items:center;background:#fff;border:1px solid #d1d5db;border-left:5px solid #9ca3af;border-radius:8px;padding:8px 10px;margin-bottom:6px}
 table.cd tr.k{border-left-color:#ffc000;background:#fff8e1}
 table.cd tr.k td{background:transparent;box-shadow:none}
 table.cd td{padding:0;border:0;text-align:left}
 table.cd td.c-tr{grid-area:tr;font-size:15px}table.cd td.c-rt{grid-area:rt;font-size:12px;color:#4b5563}table.cd td.c-d{grid-area:d;font-size:12px;font-weight:700}
 table.cd td.c-a{grid-area:a;padding:2px 8px;border-radius:6px}table.cd td.c-b{grid-area:b;padding:2px 8px;border-radius:6px}
 table.cd td.c-a::after{content:" \2192";}
 table.cd td.c-g{grid-area:g}table.cd td.c-t{grid-area:t;font-size:11px;color:#4b5563;white-space:nowrap}table.cd td.c-x{grid-area:x;font-size:12px;color:#4b5563}
 table.cd tr.k td.v-Y,table.cd tr.k td.v-m,table.cd tr.k td.v-l,table.cd tr.k td.v-c,table.cd tr.k td.v-N,table.cd tr.k td.v-NA{background:inherit}
 table.cd td.v-Y{background:#cdeccd!important}table.cd td.v-m{background:#fde68a!important}table.cd td.v-l{background:#fdba74!important}table.cd td.v-c{background:#c2410c!important}table.cd td.v-N{background:#fecaca!important}table.cd td.v-NA{background:#f3f4f6!important}
 table.cd tr.grp{display:block;border:0;background:#dbe7f3;padding:5px 10px;border-radius:6px;position:sticky;top:44px;z-index:4}
 table.cd tr.grp td{background:transparent;position:static;padding:0}
 table.cd tr.emp{display:block}
}
</style></head><body>
<header><h1>ตั๋วยูนนาน – First class (ชั้น 1) วันเดินทาง 10–23 ธ.ค. 2026</h1>
<div class="hrow"><span class="age" id="age" role="status"></span><button class="rl" onclick="location.reload()">โหลดใหม่</button></div>
<div class="sub" id="meta" style="margin-top:6px"></div></header>
<nav class="tabs" role="tablist" aria-label="หมวดข้อมูล"><button id="tb1" role="tab" aria-selected="true" aria-controls="p1">ภาพรวม</button><button id="tb2" role="tab" aria-selected="false" aria-controls="p2" tabindex="-1"><span class="lf">รายละเอียดที่</span>เปลี่ยนแปลง <span id="tbn"></span></button><button id="tb3" role="tab" aria-selected="false" aria-controls="p3" tabindex="-1"><span class="lf">วันเปิดขายใหม่ 24–31 ธ.ค.</span><span class="sh">วันใหม่</span> <span id="tb3n"></span></button></nav>
<main>
<details class="lgd" id="lgd"><summary>คำอธิบายสี
<span class="chip"><i class="v-Y">Y</i>20+</span><span class="chip"><i class="v-m">12</i>10–19</span><span class="chip"><i class="v-l">6</i>4–9</span><span class="chip"><i class="v-c">2</i>1–3</span><span class="chip"><i class="v-N">N</i>หมด</span><span class="chip"><i class="v-NA">NA</i></span></summary>
<div class="lgb">
<span><b>Y</b> = ที่นั่งเหลือ 20 ขึ้นไป</span><span><b>ตัวเลข</b> = ที่นั่งที่เหลือ (ยิ่งน้อยสีส้มยิ่งเข้ม)</span><span><b>N</b> = หมด</span><span><b>NA</b> = ไม่พบเที่ยว</span>
<span><b>*x</b> = มีเที่ยวแต่ยังไม่เปิดขาย</span><span><b>ERR</b> = ระบบยังไม่เปิดวันนั้น</span>
<span><b>ขอบประ + เวลาเล็ก</b> = วันผ่านแล้ว แสดงค่าจริงสุดท้าย (เวลาที่เห็นล่าสุด)</span>
<span><b>N/1</b> = สองขา: สีตามขาที่ดีกว่า (มีที่นั่ง = นับว่ามีตั๋ว)</span>
<span><b style="color:#047857">มุมเขียว</b> / <b style="color:#b91c1c">มุมแดง</b> = เพิ่ม/ลดจากรอบแรก (<span id="ft">18:49</span>)</span>
<span><b style="color:#2563EB">กรอบหนา</b> = เปลี่ยนใน 3 ชม. ล่าสุด (เขียวเพิ่ม แดงลด)</span>
<span><b>★</b> = วันเปิดขายใหม่ (24 ธ.ค. ขึ้นไป)</span><span><b>แถบเหลือง</b> = 4 เที่ยวหลัก</span>
</div></details>
<div class="pane on" id="p1" role="tabpanel" aria-labelledby="tb1">
<h2>ตั๋ววันที่ต้องเดินทางจริง (First class)</h2><div class="real" id="real"></div>
<div class="small" style="margin-top:6px">เวลาออก/ถึงอ่านจาก 12306 (ขบวนเดียวกันวันที่ 23 ธ.ค.) เวลาเปิดขายใช้ตามที่ตั้งไว้ในสคริปต์จอง ตั๋ววันเดินทางจริงยังไม่เปิดขาย ระบบขายล่วงหน้าถึงแค่ 23 ธ.ค. จะเปลี่ยนเป็น "เปิดขายแล้ว" ตอนข้อมูลของวันนั้นปรากฏ ช่อง "วันที่ 23 ธ.ค." ใช้ดูแนวโน้มของเที่ยวเดียวกันไปก่อน</div>
<h2>เที่ยวที่ใช้จริง (สรุปทุกวันเดินทาง)</h2><div class="cards" id="cards"></div>
<div id="tables"></div></div>
<div class="pane" id="p2" role="tabpanel" aria-labelledby="tb2">
<h2>รายละเอียดที่เปลี่ยนแปลง</h2>
<div class="small" id="chsum"></div>
<div class="f"><button class="on" data-f="all">ทั้งหมด</button><button data-f="up">ตั๋วเพิ่ม ▲</button><button data-f="down">ตั๋วลด ▼</button><button data-f="key">เฉพาะ 4 เที่ยวหลัก</button></div>
<div class="wrap lw"><table class="lg cd" id="lg"></table></div><button class="more" id="lgmore" style="display:none"></button>
<h2>เทียบกับรอบแรก (9 ธ.ค. 18:49) ทุกช่องที่ต่างไป</h2>
<div class="wrap lw"><table class="lg cd" id="df"></table></div>
<h2>วันเดินทางแล้วกลายเป็น NA: ข้อมูลจริงล่าสุดก่อนหาย</h2>
<div class="wrap lw"><table class="lg cd" id="lr"></table></div></div>
<div class="pane" id="p3" role="tabpanel" aria-labelledby="tb3">
<h2>ตั๋ววันเดินทางที่เพิ่งเปิดขาย (24–31 ธ.ค.) First class</h2>
<div class="small" id="exsum"></div>
<div id="extables"></div>
<h2>วันที่เปิดขายแล้ว: เวลาที่เห็นตั๋วครั้งแรก</h2>
<div class="wrap lw"><table class="lg cd" id="exop"></table></div>
<h2>การเปลี่ยนแปลงของวันที่เพิ่งเปิดขาย</h2>
<div class="wrap lw"><table class="lg cd" id="exlg"></table></div></div>
<p class="small">คลิกช่องในตารางเพื่อเปิดหน้าจอง 12306 ของเที่ยวและวันนั้น (ต้องล็อกอินและกดจองเอง)<br>หน้านี้ไม่รีเฟรชเอง: กด "โหลดใหม่" ข้อมูลอัปเดตโดย Claude ทุก ~15 นาที (ตัวเฝ้าเช็ก 12306 ทุก 5 นาที) ไม่ใช่เรียลไทม์ 100% ใช้ดูเท่านั้น การจองต้องทำเองในแอป/เว็บ 12306</p>
</main>
<script id="d" type="application/json">__DATA__</script>
<script>
(function(){
var P=JSON.parse(document.getElementById('d').textContent);
function sc(v){if(!v||v==='ERR'||v==='NA')return null;var b=null;v.split('/').forEach(function(p){p=p.replace(/x$/,'');var s=null;if(p==='N'||p==='-')s=0;else if(p==='Y')s=1000;else if(/^\d+$/.test(p))s=+p;if(s!==null)b=b===null?s:Math.max(b,s)});return b}
function cls(v){if(v==='NA'||v==='ERR')return 'v-NA';var s=sc(v);if(s===null)return 'v-NA';return s===0?'v-N':(s>=1000?'v-Y':(s>=10?'v-m':(s>=4?'v-l':'v-c')))}
function two(v){return v&&String(v).indexOf('/')>0}
var ST={KMM:'昆明',LHM:'丽江',EUM:'香格里拉'};var RT={KMMLHM:['KMM','LHM'],LHMEUM:['LHM','EUM'],EUMLHM:['EUM','LHM'],LHMKMM:['LHM','KMM']};
function bk(rk,d){var a=RT[rk][0],b=RT[rk][1];return 'https://kyfw.12306.cn/otn/leftTicket/init?linktypeid=dc&fs='+encodeURIComponent(ST[a])+','+a+'&ts='+encodeURIComponent(ST[b])+','+b+'&date=2026-12-'+(d<10?'0'+d:d)+'&flag=N,N,Y'}
function txt(v){return v==null?'-':String(v).replace(/x$/,'')}
var MON=['ม.ค.','ก.พ.','มี.ค.','เม.ย.','พ.ค.','มิ.ย.','ก.ค.','ส.ค.','ก.ย.','ต.ค.','พ.ย.','ธ.ค.'];
function dayLbl(s){return parseInt(s.slice(8,10),10)+' '+MON[parseInt(s.slice(5,7),10)-1]}
function sh(t){return dayLbl(t)+' '+t.slice(11,16)}
document.getElementById('meta').textContent='ข้อมูลล่าสุดจาก 12306: '+P.updated+' (เวลาไทย) · สร้างหน้า '+P.built;
if(P.firstT)document.getElementById('ft').textContent=P.firstT.slice(11,16);
var UP=new Date(P.updated.replace(' ','T')+':00+07:00').getTime();
function age(){var m=Math.max(0,Math.floor((Date.now()-UP)/6e4));var e=document.getElementById('age');var c=m<20?'g':(m<=60?'a':'r');e.className='age '+c;
 e.textContent='อัปเดต '+(window.__LT?new Date(window.__LT+7*36e5).toISOString().slice(11,16):P.updated.slice(11,16))+' · '+(m<60?m+' นาทีที่แล้ว':Math.floor(m/60)+' ชม. '+(m%60)+' นาทีที่แล้ว')+(c==='r'?' · ข้อมูลเก่า กดโหลดใหม่':'')}
age();setInterval(age,30000);
var wbs=[];
function chk(wb,w){wb.classList.toggle('mr',w.scrollLeft+w.clientWidth<w.scrollWidth-4)}
function chkAll(){wbs.forEach(function(x){chk(x[0],x[1])})}
function mkTable(html){var wb=document.createElement('div');wb.className='wb';var w=document.createElement('div');w.className='wrap';w.innerHTML=html;wb.appendChild(w);w.addEventListener('scroll',function(){chk(wb,w)});wbs.push([wb,w]);return wb}
window.addEventListener('resize',chkAll);

var TT={'C86':'10:15→13:44 · 3ชม.29','C454':'10:29→14:43 · 4ชม.14','C441':'07:50→09:25 · 1ชม.35','C989':'07:30→08:54 · 1ชม.24','C985':'09:41→11:22 · 1ชม.41','C987':'12:05→13:18 · 1ชม.13','C88':'17:25→18:35 · 1ชม.10','C442':'19:02→20:15 · 1ชม.13','C374':'15:25→16:48 · 1ชม.23','C988':'15:01→16:14 · 1ชม.13','C396':'09:09→13:45 · 4ชม.36 (บางวัน 14:11 · 5ชม.02)','C452':'08:08→12:02 · 3ชม.54','C644':'08:39→12:50 · 4ชม.11','C640':'11:32→16:03 · 4ชม.31','C456':'13:01→17:01 · 4ชม.00'};
function tt(n){return TT[n]?'<span class="tt">'+TT[n]+'</span>':''}
function trc(n){var key=P.key.indexOf(n)>=0;return '<td class="tr'+(key?' key':'')+'" title="'+(TT[n]||'')+'"><span class="nm">'+n+'</span>'+tt(n)+'</td>'}
function pill(v){var s=document.createElement('span');s.className='pl '+cls(v);s.textContent=txt(v);return s}

var CDS=[];
function cdUpd(){CDS.forEach(function(c){var ms=c.t-Date.now();if(ms>0){var dd=Math.floor(ms/864e5),hh=Math.floor(ms%864e5/36e5),mm=Math.floor(ms%36e5/6e4);c.e.textContent='อีก '+dd+' วัน '+hh+' ชม. '+mm+' น. ถึงวันเปิดขาย'}else c.e.textContent='ถึงวันเปิดขายแล้ว'})}
var REAL=[{tn:'C86',rk:'KMMLHM',ln:'คุนหมิงใต้ (KMM) → ลี่เจียง',tm:'ออก 10:15 ถึง 13:44',day:26,rel:'2026-12-12T13:30:00+07:00',relTxt:'12 ธ.ค. 13:30',off:'',bad:0},
{tn:'C88',rk:'EUMLHM',ln:'แชงกรีล่า (EUM) → ลี่เจียง',tm:'ออก 17:25 ถึง 18:35',day:29,rel:'2026-12-15T14:00:00+07:00',relTxt:'15 ธ.ค. 14:00',off:'',bad:0},
{tn:'C441',rk:'LHMEUM',ln:'ลี่เจียง → แชงกรีล่า (EUM)',tm:'ออก 07:50 ถึง 09:25',day:29,rel:'2026-12-15T15:15:00+07:00',relTxt:'15 ธ.ค. 15:15',off:'',bad:0},
{tn:'C396',rk:'LHMKMM',ln:'ลี่เจียง → คุนหมิงใต้ (KMM)',tm:'ออก 09:09 ถึง 13:45',day:30,rel:'2026-12-16T15:15:00+07:00',relTxt:'16 ธ.ค. 15:15',off:'',bad:0}];
var RL=document.getElementById('real');
REAL.forEach(function(x){var v=P.grid[x.rk+'|'+x.tn+'|'+x.day];
 var onSale=v!==undefined;var s=onSale?sc(v):null;var cls2,lab;
 if(!onSale){cls2='wait';lab='ยังไม่เปิดขาย'}else if(s===0){cls2='sold';lab='เปิดขายแล้ว · ชั้น 1 หมด'}else{cls2='open';lab='เปิดขายแล้ว · ชั้น 1 มีตั๋ว'}
 var d23=P.grid[x.rk+'|'+x.tn+'|23'];
 var el=document.createElement('div');el.className='rc';
 el.innerHTML='<div class="r1"><span class="bd"></span><span class="dy"></span><span class="st '+cls2+'"></span></div><div class="ln a"></div><div class="ln b"></div><div class="ln o"></div><div class="r3"><div><div class="ln c"></div><div class="cd"></div></div><a class="bkb" target="_blank" rel="noopener">เปิดหน้าจอง</a></div>';
 el.querySelector('.bd').textContent=x.tn;el.querySelector('.dy').textContent=x.day+' ธ.ค.';
 el.querySelector('.a').textContent=x.ln+' · '+x.tm;
 el.querySelector('.b').textContent='เปิดขาย '+x.relTxt;var o=el.querySelector('.o');if(x.off){o.textContent=x.off;o.style.cssText='font-size:12px;color:'+(x.bad?'#b91c1c':'#4b5563')+';font-weight:'+(x.bad?'bold':'normal')}else o.style.display='none';
 el.querySelector('.st').textContent=lab+(onSale?' ('+txt(v)+')':'');
 var c=el.querySelector('.c');c.appendChild(document.createTextNode('ดูแนวโน้ม: วันที่ 23 ธ.ค. = '));c.appendChild(d23?pill(d23):document.createTextNode('-'));
 CDS.push({e:el.querySelector('.cd'),t:new Date(x.rel).getTime()});el.querySelector('.bkb').href=bk(x.rk,x.day);RL.appendChild(el)});
cdUpd();setInterval(cdUpd,60000);
function isPast(k,v){return (v==='ERR'||v==='NA')&&!!P.lastreal[k]}
var cards=document.getElementById('cards');
P.routes.forEach(function(r){r.trains.forEach(function(tn){if(P.key.indexOf(tn)<0)return;
 var open=0,den=0;for(var d=10;d<=23;d++){var k=r.k+'|'+tn+'|'+d,v=P.grid[k];if(isPast(k,v))continue;den++;var s=sc(v);if(s>0)open++}
 var el=document.createElement('div');el.className='card';
 el.innerHTML='<div class="h"><span class="bd"></span><span class="small"></span></div><div class="n"><b></b> / <span class="dn2"></span> วัน มีตั๋ว</div><div class="small"></div>';
 el.querySelector('.bd').textContent=tn;el.querySelector('.h .small').textContent=r.name;
 el.querySelector('.n b').textContent=open;el.querySelector('.dn2').textContent=den;
 var d23=P.grid[r.k+'|'+tn+'|23'];var l=el.lastChild;l.appendChild(document.createTextNode('วันที่ 23 ธ.ค. (วันเปิดขายล่าสุด): '));l.appendChild(d23?pill(d23):document.createTextNode('-'));cards.appendChild(el)})});
var KEYS=P.key;var rn={};P.routes.forEach(function(r){rn[r.k]=r.name});
var A=P.events.map(function(e){return {t:e.time_thai,rk:e.route,route:rn[e.route]||e.route,day:e.travel_day,train:e.train,from:e.from,to:e.to,up:e.direction==='up'}});
var REC={};A.forEach(function(e){var k=e.rk+'|'+e.train+'|'+e.day;if(REC[k])return;var et=new Date(e.t.replace(' ','T')+':00+07:00').getTime();if(UP-et<=3*36e5)REC[k]=e});
function tagH(up){return '<span class="tag '+(up?'u':'d')+'">'+(up?'เพิ่ม ▲':'ลด ▼')+'</span>'}
function krow(tn){return KEYS.indexOf(tn)>=0?' class="k"':''}
var LIM=60,logAll=false,logF='all';
function drawLog(f){logF=f;var rows=A.filter(function(e){return f==='all'||(f==='up'&&e.up)||(f==='down'&&!e.up)||(f==='key'&&KEYS.indexOf(e.train)>=0)});
 var t='<tr><th>เวลา (ไทย)</th><th>เที่ยว</th><th>เส้นทาง</th><th>วันเดินทาง</th><th>จาก</th><th>เป็น</th><th></th></tr>';
 if(!rows.length)t+='<tr class="emp"><td colspan="7" class="small">ยังไม่มีการเปลี่ยนแปลงในหมวดนี้ (ตัวเฝ้าเริ่ม 9 ธ.ค. 19:04)</td></tr>';
 var lim=(!logAll&&window.innerWidth<=600)?LIM:rows.length,last='';
 rows.slice(0,lim).forEach(function(e){var g=e.t.slice(0,10);if(g!==last){last=g;t+='<tr class="grp"><td colspan="7">'+dayLbl(g)+'</td></tr>'}
  t+='<tr'+krow(e.train)+'><td class="c-t">'+e.t.slice(11,16)+'</td><td class="c-tr"><b>'+e.train+'</b></td><td class="c-rt">'+e.route+'</td><td class="c-d">'+e.day+' ธ.ค.</td><td class="c-a '+cls(e.from)+'">'+txt(e.from)+'</td><td class="c-b chg '+cls(e.to)+'">'+txt(e.to)+'</td><td class="c-g">'+tagH(e.up)+'</td></tr>'});
 document.getElementById('lg').innerHTML=t;
 var mb=document.getElementById('lgmore');if(lim<rows.length){mb.style.display='block';mb.textContent='แสดงทั้งหมด ('+rows.length+' เหตุการณ์ · แสดงอยู่ '+lim+')'}else mb.style.display='none'}
document.getElementById('lgmore').onclick=function(){logAll=true;drawLog(logF)};
var nu=A.filter(function(e){return e.up}).length;
document.getElementById('chsum').textContent='ตั๋วเพิ่ม '+nu+' ครั้ง · ตั๋วลด '+(A.length-nu)+' ครั้ง ตั้งแต่ตัวเฝ้าเริ่ม (ล่าสุด '+P.updated+')';
document.querySelectorAll('.f button').forEach(function(b){b.onclick=function(){document.querySelectorAll('.f button').forEach(function(x){x.classList.remove('on')});b.classList.add('on');drawLog(b.dataset.f)}});
drawLog('all');
var D=[];var XE=P.ext||{latest:{},first:{},lastreal:{}};P.routes.forEach(function(r){r.trains.forEach(function(tn){for(var d=10;d<=31;d++){var k=r.k+'|'+tn+'|'+d,a=d>23?XE.first[k]:P.first[k],b=d>23?XE.latest[k]:P.grid[k];if(d<=23&&b==='ERR'&&P.lastreal[k])b=P.lastreal[k].v;if(d>23&&(b===undefined||b==='ERR'||b.indexOf('*x')>=0&&a===undefined))continue;if(a!==undefined&&b!==undefined&&a!==b){var sa=sc(a),sb=sc(b);D.push({r:r.name,rk:r.k,tn:tn,d:d,a:a,b:b,up:(sa!==null&&sb!==null&&sb>sa)})}}})});
function lrv(x){var k=x.rk+'|'+x.tn+'|'+x.d;var q=x.d>23?(XE.lastreal||{})[k]:(P.lastreal||{})[k];return q?'<b>'+txt(q.v)+'</b> <span class="small">('+q.t+')</span>':'<span class="small">-</span>'}
var h='<tr><th>เที่ยว</th><th>เส้นทาง</th><th>วันเดินทาง</th><th>รอบแรก</th><th>ตอนนี้</th><th></th><th>ยอดจริงก่อนปิด</th></tr>';
if(!D.length)h+='<tr class="emp"><td colspan="7" class="small">ยังเหมือนรอบแรกทุกช่อง</td></tr>';
D.forEach(function(x){h+='<tr'+krow(x.tn)+'><td class="c-tr"><b>'+x.tn+'</b></td><td class="c-rt">'+x.r+'</td><td class="c-d">'+x.d+' ธ.ค.</td><td class="c-a '+cls(x.a)+'">'+txt(x.a)+'</td><td class="c-b chg '+cls(x.b)+'">'+txt(x.b)+'</td><td class="c-g">'+tagH(x.up)+'</td><td class="c-x">'+(x.b==='NA'?lrv(x):'')+'</td></tr>'});
document.getElementById('df').innerHTML=h;
var LR=Object.keys(P.lastreal||{}).map(function(k){var q=k.split('|');return {r:q[0],tn:q[1],d:q[2],v:P.lastreal[k].v,t:P.lastreal[k].t,n:P.lastreal[k].n}});
var lh='<tr><th>เที่ยว</th><th>เส้นทาง</th><th>วัน</th><th>ค่าจริงล่าสุด</th><th>เห็นครั้งสุดท้าย</th><th>เริ่มเป็น NA</th></tr>';
if(!LR.length)lh+='<tr class="emp"><td colspan="6" class="small">ยังไม่มี</td></tr>';
LR.forEach(function(x){lh+='<tr'+krow(x.tn)+'><td class="c-tr"><b>'+x.tn+'</b></td><td class="c-rt">'+(rn[x.r]||x.r)+'</td><td class="c-d">'+x.d+' ธ.ค.</td><td class="c-b chg '+cls(x.v)+'">'+txt(x.v)+'</td><td class="c-t">เห็นล่าสุด '+x.t+'</td><td class="c-x">เริ่มเป็น NA '+x.n+'</td></tr>'});
document.getElementById('lr').innerHTML=lh;
document.getElementById('tbn').textContent='('+D.length+')';document.getElementById('tb2').title='รายละเอียดที่เปลี่ยนแปลง ('+A.length+' เหตุการณ์ · '+D.length+' ช่องต่างจากรอบแรก)';
var TABS=['1','2','3'];
function sw(n,nohash){n=String(n);TABS.forEach(function(x){var on=x===n;document.getElementById('p'+x).classList.toggle('on',on);var b=document.getElementById('tb'+x);b.setAttribute('aria-selected',on?'true':'false');b.tabIndex=on?0:-1});if(!nohash)location.hash=n==='2'?'changes':n==='3'?'new':'';chkAll()}
TABS.forEach(function(x){var b=document.getElementById('tb'+x);b.onclick=function(){sw(x)};b.onkeydown=function(ev){var i=TABS.indexOf(x),j=ev.key==='ArrowRight'?i+1:ev.key==='ArrowLeft'?i-1:-1;if(j<0||j>2)return;ev.preventDefault();sw(TABS[j]);document.getElementById('tb'+TABS[j]).focus()}});
if(location.hash==='#changes')sw(2,1);if(location.hash==='#new')sw(3,1);
if(window.innerWidth>=700)document.getElementById('lgd').open=true;

(function(){var X=P.ext||{latest:{},opened:{},events:[]};var DAYS=[24,25,26,27,28,29,30,31];
 var nOpen=Object.keys(X.opened).length;
 document.getElementById('exsum').textContent='เฝ้าวันที่ 24–31 ธ.ค. ทุก 5 นาที (ถี่ขึ้นช่วงเปิดขาย 12:30–16:30) · วันที่เปิดขายแล้ว '+nOpen+' ช่อง · ข้อมูลล่าสุด '+(X.lastT||'-')+' · ค่า "*x" = มีเที่ยวแต่ยังไม่เปิดขาย, "ERR" = ระบบยังไม่เปิดวันนั้น';
 var T3=document.getElementById('extables');
 P.routes.forEach(function(r){var h=document.createElement('h2');h.textContent=r.name+' ('+r.k+')';T3.appendChild(h);
  var lastOp=23;DAYS.forEach(function(d){r.trains.forEach(function(tn){if(X.opened[r.k+'|'+tn+'|'+d]&&d>lastOp)lastOp=d})});
  var sep=DAYS.filter(function(d){return d<=lastOp}),mg=DAYS.filter(function(d){return d>lastOp});if(mg.length===1){sep=sep.concat(mg);mg=[]}
  var t='<table><tr><th>เที่ยว</th>';sep.forEach(function(d){t+='<th>'+d+'</th>'});if(mg.length)t+='<th colspan="1" style="min-width:110px">'+mg[0]+'–'+mg[mg.length-1]+'</th>';t+='</tr>';
  r.trains.forEach(function(tn){t+='<tr'+(P.key.indexOf(tn)>=0?' class="kr"':'')+'>'+trc(tn);
   sep.forEach(function(d){var k=r.k+'|'+tn+'|'+d,v=X.latest[k];var op=X.opened[k];
    var c=v===undefined?'v-NA':(op?cls(v):'v-NA');
    t+='<td data-k="'+k+'" class="g '+c+(op&&two(v)?' two':'')+(op?'':' sm')+'" title="'+(op?('เห็นตั๋วครั้งแรก '+op):'ยังไม่เปิดขาย')+'">'+(v===undefined?'-':(op?txt(v):(v==='ERR'?'ยังไม่เปิด':'รอเปิดขาย')))+'</td>'});
   if(mg.length){var vs=mg.map(function(d){return X.latest[r.k+'|'+tn+'|'+d]});var ti=mg.map(function(d,i){return d+': '+(vs[i]===undefined?'-':vs[i])}).join(', ');
    var allE=vs.every(function(v){return v==='ERR'}),allW=vs.every(function(v){return v!==undefined&&v!=='ERR'});
    t+='<td class="g v-NA sm" title="'+ti+'">'+(allE?'ยังไม่เปิด':(allW?'รอเปิดขาย':'รอ / ยังไม่เปิด'))+'</td>'}
   t+='</tr>'});
  t+='</table>';T3.appendChild(mkTable(t))});
 var oh='<tr><th>เที่ยว</th><th>เส้นทาง</th><th>วัน</th><th>เห็นครั้งแรก (ไทย)</th><th>ค่าตอนนี้</th></tr>';var ok=Object.keys(X.opened).sort(function(a,b){return X.opened[a]<X.opened[b]?-1:1});
 if(!ok.length)oh+='<tr class="emp"><td colspan="5" class="small">ยังไม่มีวันไหนเปิดขาย (24 ธ.ค. เปิดขาย 10 ธ.ค. ตามรอบของแต่ละเที่ยว)</td></tr>';
 ok.forEach(function(k){var q=k.split('|');oh+='<tr'+krow(q[1])+'><td class="c-tr"><b>'+q[1]+'</b></td><td class="c-rt">'+(rn[q[0]]||q[0])+'</td><td class="c-d">'+q[2]+' ธ.ค.</td><td class="c-t">เห็นครั้งแรก '+X.opened[k]+'</td><td class="c-b chg '+cls(X.latest[k])+'">'+txt(X.latest[k])+'</td></tr>'});
 document.getElementById('exop').innerHTML=oh;
 var eh='<tr><th>เวลา (ไทย)</th><th>เที่ยว</th><th>เส้นทาง</th><th>วัน</th><th>จาก</th><th>เป็น</th><th></th></tr>';
 if(!X.events.length)eh+='<tr class="emp"><td colspan="7" class="small">ยังไม่มีการเปลี่ยนแปลง</td></tr>';
 var last='';
 X.events.forEach(function(e){var a=sc(e.from),b=sc(e.to);var up=(b!==null&&(a===null||b>a));var g=e.t.slice(0,10);if(g!==last){last=g;eh+='<tr class="grp"><td colspan="7">'+dayLbl(g)+'</td></tr>'}
  eh+='<tr'+krow(e.train)+'><td class="c-t">'+e.t.slice(11,16)+'</td><td class="c-tr"><b>'+e.train+'</b></td><td class="c-rt">'+(rn[e.route]||e.route)+'</td><td class="c-d">'+e.day+' ธ.ค.</td><td class="c-a '+cls(e.from)+'">'+txt(e.from)+'</td><td class="c-b chg '+cls(e.to)+'">'+txt(e.to)+'</td><td class="c-g">'+tagH(up)+'</td></tr>'});
 document.getElementById('exlg').innerHTML=eh;
 document.getElementById('tb3n').textContent='('+nOpen+')';document.getElementById('tb3').title='วันเปิดขายใหม่ 24–31 ธ.ค. ('+nOpen+' ช่องเปิดขาย)';
})();
var T=document.getElementById('tables');
P.routes.forEach(function(r){var h=document.createElement('h2');h.textContent=r.name+' ('+r.k+')';T.appendChild(h);
 var t='<table><tr><th>เที่ยว</th>';var MAXD=23;Object.keys((P.ext&&P.ext.opened)||{}).forEach(function(k){var dd=parseInt(k.split('|')[2],10);if(dd>MAXD)MAXD=dd});for(var d=10;d<=MAXD;d++)t+='<th>'+d+(d>23?' ★':'')+'</th>';t+='</tr>';
 r.trains.forEach(function(tn){t+='<tr'+(P.key.indexOf(tn)>=0?' class="kr"':'')+'>'+trc(tn);
  for(var d=10;d<=MAXD;d++){var ek=r.k+'|'+tn+'|'+d;if(d>23){var ev=P.ext&&P.ext.latest?P.ext.latest[ek]:undefined;var real=ev!==undefined&&ev.indexOf('*x')<0&&ev!=='ERR';t+='<td data-k="'+ek+'" class="g '+(real?cls(ev)+(two(ev)?' two':''):'v-NA sm')+' lk" title="วันใหม่ ติดตามทุก 5 นาที"><a href="'+bk(r.k,d)+'" target="_blank" rel="noopener">'+(real?txt(ev):'<span class="small">รอเปิด</span>')+'</a></td>';continue}
   var k=r.k+'|'+tn+'|'+d,v=P.grid[k],f=P.first[k],LRr=P.lastreal[k];var past=isPast(k,v);var shown=past?LRr.v:v;
   var a=sc(f),b=sc(shown);var ch=(a!==null&&b!==null)?(b>a?' up':(b<a?' dn':'')):'';var rc=past?null:REC[k];var rcl=rc?(' rec '+(rc.up?'rup':'rdn')):'';
   var ttl=(past?'วันผ่านแล้ว · ค่าจริงสุดท้าย '+txt(LRr.v)+' เวลา '+LRr.t+' (ตอนนี้ระบบแสดง '+v+')':(f!==undefined&&f!==shown?('รอบแรก '+txt(f)+' → ตอนนี้ '+txt(shown)):'ไม่เปลี่ยน'))+(rc?' · เปลี่ยนล่าสุด '+rc.t.slice(11,16)+' '+txt(rc.from)+' → '+txt(rc.to):'')+' · คลิกเปิดหน้าจอง';
   t+='<td data-k="'+k+'" class="g '+cls(shown)+(two(shown)?' two':'')+(past?' past':'')+ch+rcl+' lk" title="'+ttl+'"><a href="'+bk(r.k,d)+'" target="_blank" rel="noopener">'+txt(shown)+(past?'<span class="pt">'+LRr.t.slice(11)+'</span>':'')+'</a></td>'}t+='</tr>'});
 t+='</table>';T.appendChild(mkTable(t))});
chkAll();

/*LIVE*/
(function(){
 var LK=[],ORD=[];P.routes.forEach(function(r){r.trains.forEach(function(tn){LK.push([r.k,tn])})});
 var MAINT=['C86','C454','C441','C989','C985','C987','C88','C442','C374','C988','C396','C644','C640','C456'];
 function decF(s){var o=[];s.split(' ').forEach(function(tk){var i=tk.lastIndexOf('~');if(i<0){o.push(tk);return}var v=tk.slice(0,i),n=+tk.slice(i+1);for(var j=0;j<n;j++)o.push(v)});return o}
 var RK={C86:'KMMLHM',C454:'KMMLHM',C441:'LHMEUM',C989:'LHMEUM',C985:'LHMEUM',C987:'LHMEUM',C88:'EUMLHM',C442:'EUMLHM',C374:'EUMLHM',C988:'EUMLHM',C396:'LHMKMM',C644:'LHMKMM',C640:'LHMKMM',C456:'LHMKMM'};
 var NT={KMMLHM:['C86','C454'],LHMEUM:['C441','C989','C985','C987'],EUMLHM:['C88','C442','C374','C988'],LHMKMM:['C396','C644','C640','C456']};
 var BASE={KMMLHM:0,LHMEUM:28,EUMLHM:84,LHMKMM:140};
 var LV={},liveT=null,liveBox=null;
 var A0=A.slice(),XEV0=(P.ext&&P.ext.events)||[];
 function upf(a,b){var x=sc(a),y=sc(b);return y!==null&&(x===null||y>x)}
 function mergeEv(ev){var seen={},m=[],x=[];
  ev.forEach(function(e){var key=[e.t,e.rk,e.train,e.day,e.from,e.to].join('|');if(seen[key])return;seen[key]=1;
   if(+e.day<=23)m.push({t:e.t,rk:e.rk,route:rn[e.rk]||e.rk,day:e.day,train:e.train,from:e.from,to:e.to,up:upf(e.from,e.to)});
   else x.push({t:e.t,route:e.rk,train:e.train,day:String(e.day),from:e.from,to:e.to})});
  var have={};A0.forEach(function(e){have[[e.t.slice(0,16),e.rk,e.train,String(e.day),e.from,e.to].join('|')]=1});
  m=m.filter(function(e){return !have[[e.t.slice(0,16),e.rk,e.train,String(e.day),e.from,e.to].join('|')]});
  A=m.concat(A0);A.sort(function(p,q){return p.t<q.t?1:(p.t>q.t?-1:0)});
  var nu=A.filter(function(e){return e.up}).length;document.getElementById('chsum').textContent='ตั๋วเพิ่ม '+nu+' ครั้ง · ตั๋วลด '+(A.length-nu)+' ครั้ง ตั้งแต่ตัวเฝ้าเริ่ม (สด · ล่าสุด '+(liveT?new Date(liveT+7*36e5).toISOString().slice(0,16).replace('T',' '):P.updated)+')';
  drawLog(logF);
  var haveX={};XEV0.forEach(function(e){haveX[[e.t.slice(0,16),e.route,e.train,String(e.day),e.from,e.to].join('|')]=1});
  x=x.filter(function(e){return !haveX[[e.t.slice(0,16),e.route,e.train,e.day,e.from,e.to].join('|')]});
  var all=x.concat(XEV0);all.sort(function(p,q){return p.t<q.t?1:(p.t>q.t?-1:0)});
  var eh='<tr><th>เวลา (ไทย)</th><th>เที่ยว</th><th>เส้นทาง</th><th>วัน</th><th>จาก</th><th>เป็น</th><th></th></tr>';
  if(!all.length)eh+='<tr class="emp"><td colspan="7" class="small">ยังไม่มีการเปลี่ยนแปลง</td></tr>';
  var last='';all.slice(0,300).forEach(function(e){var up=upf(e.from,e.to);var g=e.t.slice(0,10);if(g!==last){last=g;eh+='<tr class="grp"><td colspan="7">'+dayLbl(g)+'</td></tr>'}
   eh+='<tr'+krow(e.train)+'><td class="c-t">'+e.t.slice(11,16)+'</td><td class="c-tr"><b>'+e.train+'</b></td><td class="c-rt">'+(rn[e.route]||e.route)+'</td><td class="c-d">'+e.day+' ธ.ค.</td><td class="c-a '+cls(e.from)+'">'+txt(e.from)+'</td><td class="c-b chg '+cls(e.to)+'">'+txt(e.to)+'</td><td class="c-g">'+tagH(up)+'</td></tr>'});
  document.getElementById('exlg').innerHTML=eh}

 function applyLive(){var cs=document.querySelectorAll('td[data-k]');for(var i=0;i<cs.length;i++){try{var td=cs[i],k=td.getAttribute('data-k');if(!(k in LV))continue;var v=String(LV[k]);var day=+k.split('|')[2];var a=td.querySelector('a');
   var dead=(v==='ERR'||v==='NA');var LR=(dead&&day<=23&&P.lastreal&&P.lastreal[k])?P.lastreal[k]:null;var shown=LR?LR.v:v;
   var vc=(v==='ERR'||v==='NA')&&!LR?'v-NA':cls(shown);
   if(day>23&&(v==='ERR'||v.indexOf('*x')>=0))vc='v-NA sm';
   var rm=[];for(var q=0;q<td.classList.length;q++){var cn=td.classList[q];if(/^v-/.test(cn)||cn==='two'||cn==='sm'||cn==='past')rm.push(cn)}
   rm.forEach(function(cn){td.classList.remove(cn)});
   vc.split(' ').forEach(function(cn){if(cn)td.classList.add(cn)});
   if(two(shown))td.classList.add('two');if(LR)td.classList.add('past');
   var tx=txt(shown);var tm=LR?String(LR.t).slice(11):'';
   if(a){var t0=a.firstChild;if(t0&&t0.nodeType===3){if(t0.nodeValue!==tx)t0.nodeValue=tx}else a.insertBefore(document.createTextNode(tx),a.firstChild);
    var pt=a.querySelector('.pt');if(LR){if(!pt){pt=document.createElement('span');pt.className='pt';a.appendChild(pt)}if(pt.textContent!==tm)pt.textContent=tm}else if(pt)pt.remove()}
   else if(td.textContent!==tx)td.textContent=tx;
   if(LR&&day<=23)td.title='วันผ่านแล้ว · ค่าจริงสุดท้าย '+txt(LR.v)+' เวลา '+LR.t+' (ตอนนี้ระบบแสดง '+v+')'}catch(e1){}}
 }
 function onDoc(d){if(!d||!d.F)return;try{
   var f=decF(d.F);if(f.length!==196)return;var nv={};
   for(var i=0;i<LK.length;i++){}
   Object.keys(NT).forEach(function(rk){NT[rk].forEach(function(tn,ti){for(var day=10;day<=23;day++){nv[rk+'|'+tn+'|'+day]=f[BASE[rk]+(day-10)*NT[rk].length+ti]}})});
   if(d.E){Object.keys(d.E).forEach(function(day){var row=d.E[day].split(' ');if(row.length!==14)return;MAINT.forEach(function(tn,i){nv[RK[tn]+'|'+tn+'|'+day]=String(row[i]).replace(/-x/g,'*x')})})}
   if(d.C){var cv=d.C.split(' ');if(cv.length===22)cv.forEach(function(v,i){nv['LHMKMM|C452|'+(10+i)]=String(v).replace(/-x/g,'*x')})}
   LV=nv;applyLive();   if(d.ev){try{mergeEv(d.ev)}catch(e2){}}
   var t=new Date(d.t);if(!isNaN(t)){liveT=t.getTime();window.__LT=liveT;UP=Math.max(UP,liveT);
     var hh=new Date(liveT+7*36e5).toISOString();document.getElementById('meta').textContent='ข้อมูลสด (Realtime) จาก 12306: '+hh.slice(0,10)+' '+hh.slice(11,16)+' (เวลาไทย) · ตารางประวัติอัปเดตทุก 15 นาที';age()}
  }catch(e){}}
 function boot(){try{if(!window.claude||!window.claude.use)return;window.claude.use('db').then(function(db){if(!db)return;db.doc('live/state').onSnapshot(function(s){if(s&&s.exists)onDoc(s.data())})}).catch(function(){})}catch(e){}}
 boot();
})();
})();
</script></body></html>
"""

html = html.replace("__DATA__", json.dumps(payload, ensure_ascii=False).replace("</", "<\\/"))
os.makedirs(os.path.join(D, "dash"), exist_ok=True)
out = os.path.join(D, "dash", "index.html")
open(out, "w", encoding="utf-8").write(html)
print("wrote", out, len(html), "bytes; updated", payload["updated"])
