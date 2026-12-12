import sys, re
def patch(src):
    reps = [
     ('.concat(d.orderCacheDTO ? ["cache"] : [])', '.concat(d.orderCacheDTO && d.orderCacheDTO.status !== 3 && d.orderCacheDTO.waitTime !== -2 ? ["cache"] : [])'),
     ('ATTEMPTS: 2, DRY: true', 'ATTEMPTS: 4, DRY: true'),
     ('P("sending", "confirmSingleForQueue choose=" + choose);', 'P("sending" + at, "confirmSingleForQueue choose=" + choose);'),
     ('lap("confirm"); P("confirm", cf.j', 'lap("confirm" + at); P("confirm" + at, cf.j'),
     ('P("getQueueCount", [qd.ticket', 'P("getQueueCount" + at, [qd.ticket'),
     ('if (i < 8) P("wait" + i,', 'if (i < 8) P("w" + at + "_" + i,'),
     ('const ex = await newOrder(C.FINAL_CHK_MS);\nP("done", (okc ?',
      'const ex = await newOrder(C.FINAL_CHK_MS);\nif (ex === false) { let cf2 = null; try { const q = await post("queryOrder/queryMyOrderNoComplete", { _json_att: "" }, { ms: C.FINAL_CHK_MS, tag: "F" + at }); const cc = q.j && q.j.data && q.j.data.orderCacheDTO; if (cc && cc.status === 3) cf2 = (cc.message && cc.message.message) || "queue failed"; } catch (e) {}\nif (cf2) { P("queueFail" + at, cf2); return { retry: true, ex: null, why: "queue failed after confirm: " + cf2 }; } }\nP("done", (okc ?'),
     ('P("done", "failed before confirm (nothing booked): " + r.why);', 'P("done", "nothing booked: " + r.why);'),
     ('P("done", "failed before confirm (nothing booked): " + last);', 'P("done", "nothing booked after " + (at + 1) + " attempts: " + last);'),
    ]
    for a, b in reps:
        n = src.count(a)
        if n != 1: raise SystemExit("patch miss (%d): %s" % (n, a[:60]))
        src = src.replace(a, b)
    return src
if __name__ == "__main__":
    src = open(sys.argv[1], encoding="utf8").read()
    open(sys.argv[2], "w", encoding="utf8").write(patch(src))
