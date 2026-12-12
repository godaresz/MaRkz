#!/usr/bin/env python3
"""append_c452.py '<json [{t,V[22]}]>'  -> c452_hist.csv (time_thai,travel_day,first); V = days 10..31."""
import csv, json, os, sys
from datetime import datetime, timedelta
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, "c452_hist.csv")
rows = json.loads(sys.argv[1]); new = not os.path.exists(P)
seen = set()
if not new:
    for r in csv.DictReader(open(P, encoding="utf-8")): seen.add((r["time_thai"], r["travel_day"]))
n = 0
with open(P, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    if new: w.writerow(["time_thai", "travel_day", "first"])
    for r in rows:
        t = (datetime.fromisoformat(r["t"].replace("Z", "+00:00")) + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S")
        for i, v in enumerate(r["V"]):
            if (t, str(10 + i)) in seen: continue
            w.writerow([t, 10 + i, v]); n += 1
print("c452 cells added", n)
