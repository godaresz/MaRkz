#!/usr/bin/env python3
"""For every cell that is NA now, keep the LAST REAL first-class value seen before it became NA.
Reads watch_snapshots.csv (5-min history). Writes last_real_before_NA.csv (rewritten each run, never loses a row:
a cell already in the CSV keeps its record even if the snapshot file is later trimmed)."""
import csv, os
D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "last_real_before_NA.csv")
BAD = {"NA", "ERR", "", "-"}
last = {}   # key -> (time, value) last real
na_since = {}  # key -> first time seen NA after last real
cur = {}
for r in csv.DictReader(open(os.path.join(D, "watch_snapshots.csv"), encoding="utf-8")):
    k = (r["route"], r["travel_day"], r["train"]); v = r["first"]; t = r["snap_thai"]
    cur[k] = v
    if v not in BAD:
        last[k] = (t, v); na_since.pop(k, None)
    elif v == "NA" and k in last and k not in na_since:
        na_since[k] = t
old = {}
if os.path.exists(OUT):
    for r in csv.DictReader(open(OUT, encoding="utf-8")):
        old[(r["route"], r["travel_day"], r["train"])] = r
res = dict(old)
for k, v in cur.items():
    if v == "NA" and k in last:
        res[k] = {"route": k[0], "travel_day": k[1], "train": k[2], "last_real_value": last[k][1],
                  "last_real_time_thai": last[k][0], "first_seen_NA_thai": na_since.get(k, "")}
rows = sorted(res.values(), key=lambda r: (r["route"], int(r["travel_day"]), r["train"]))
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["route", "travel_day", "train", "last_real_value", "last_real_time_thai", "first_seen_NA_thai"])
    w.writeheader(); w.writerows(rows)
print("last_real rows", len(rows))
