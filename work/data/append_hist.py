#!/usr/bin/env python3
"""Append watcher snapshots (first class only) to watch_snapshots.csv (long format, de-duplicated by time).

Usage: append_hist.py '<json list of {"t": iso_utc, "F": "<rle>"}>'
Columns: snap_thai, route, travel_day, train, first
"""
import csv, json, os, sys
from datetime import datetime, timedelta

ROUTES = [("KMMLHM", ["C86", "C454"]), ("LHMEUM", ["C441", "C989", "C985", "C987"]),
          ("EUMLHM", ["C88", "C442", "C374", "C988"]), ("LHMKMM", ["C396", "C644", "C640", "C456"])]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "watch_snapshots.csv")


def unrle(x):
    out = []
    for tok in x.split():
        if "~" in tok:
            v, n = tok.rsplit("~", 1)
            out += [v] * int(n)
        else:
            out.append(tok)
    return out


have = set()
if os.path.exists(OUT):
    have = {r["snap_thai"] for r in csv.DictReader(open(OUT, encoding="utf-8"))}
new = not os.path.exists(OUT)
exp = sum(len(t) for _, t in ROUTES) * 14
added = 0
with open(OUT, "a", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    if new:
        w.writerow(["snap_thai", "route", "travel_day", "train", "first"])
    for e in json.loads(sys.argv[1]):
        f = unrle(e["F"])
        assert len(f) == exp, (e["t"], len(f), exp)
        thai = (datetime.fromisoformat(e["t"].replace("Z", "+00:00")) + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S")
        if thai in have:
            continue
        i = 0
        for route, trains in ROUTES:
            for d in range(10, 24):
                for tn in trains:
                    w.writerow([thai, route, d, tn, f[i]]); i += 1
        have.add(thai); added += 1
print("snapshots added:", added)
