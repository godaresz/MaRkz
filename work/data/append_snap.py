#!/usr/bin/env python3
"""Append one seat snapshot to seat_history.csv (long format).

Usage: append_snap.py <iso_utc_time> <F rle> <S rle>
F and S are the RLE-encoded F/S arrays from snap_fn.js (fixed order, see snap_fn.js).
Columns: snap_thai, route, travel_day, train, first, second
"""
import csv, os, sys
from datetime import datetime, timedelta

ROUTES = [("KMMLHM", ["C86", "C454"]), ("LHMEUM", ["C441", "C989", "C985", "C987"]),
          ("EUMLHM", ["C88", "C442", "C374", "C988"]), ("LHMKMM", ["C396", "C644", "C640", "C456"])]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seat_history.csv")

def unrle(x):
    out = []
    for tok in x.split():
        if "~" in tok:
            v, n = tok.rsplit("~", 1)
            out += [v] * int(n)
        else:
            out.append(tok)
    return out


t = sys.argv[1]
# F and S are given run-length encoded: tokens separated by spaces, "value~count" for runs
f, s = unrle(sys.argv[2]), unrle(sys.argv[3])
thai = (datetime.fromisoformat(t.replace("Z", "+00:00")) + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M")
exp = sum(len(tr) for _, tr in ROUTES) * 14
assert len(f) == exp and len(s) == exp, (len(f), len(s), exp)
new = not os.path.exists(OUT)
i = 0
with open(OUT, "a", newline="") as fh:
    w = csv.writer(fh)
    if new:
        w.writerow(["snap_thai", "route", "travel_day", "train", "first", "second"])
    for route, trains in ROUTES:
        for d in range(10, 24):
            for tn in trains:
                w.writerow([thai, route, d, tn, f[i], s[i]])
                i += 1
print("appended", i, "rows at", thai)
