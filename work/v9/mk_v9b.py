# Builds leg*_v9b.js from the untouched /home/claude/out/v8 files. Read-only on v8.
import re, sys, os
SRC = "/home/claude/out/v8"; DST = "/home/claude/out/v9"
LEGS = ["leg1_C86", "leg2_C441", "leg3_C88", "leg4_C396"]

def rep(s, old, new, n=1):
    c = s.count(old)
    assert c == n, (old[:60], c)
    return s.replace(old, new)

TICK = '''let TW = null; const twMap = new Map(); let twId = 0;
if (C.TICK_WORKER) { try { const wu = URL.createObjectURL(new Blob(["onmessage=e=>{const d=e.data;setTimeout(()=>postMessage(d.id),d.ms)}"], { type: "text/javascript" })); TW = new Worker(wu); TW.onmessage = e => { const f = twMap.get(e.data); if (f) f(); }; TW.onerror = () => { TW = null; }; P("tickWorker", "on"); } catch (e) { TW = null; P("tickWorker", "off " + String(e).slice(0, 60)); } }
const tmo = (f, ms) => { let d = 0; const go = () => { if (!d) { d = 1; clearTimeout(a); twMap.delete(id); f(); } }; const id = ++twId, a = setTimeout(go, ms); if (TW) { twMap.set(id, go); try { TW.postMessage({ id, ms }); } catch (e) {} } return () => { d = 1; clearTimeout(a); twMap.delete(id); }; };
const sleep = ms => new Promise(r => tmo(r, ms));'''

VIS = '''const vlog = []; const visLog = () => { if (vlog.length < 40) vlog.push([now() - t0, document.visibilityState]); P("vis", vlog); }; document.addEventListener("visibilitychange", visLog); visLog();'''

CP = '''const srvNow = () => now() + offMs;
if (rel) for (const dt of [-60000, -10000, 0, 5000, 15000, 30000]) { const w = rel + dt - srvNow(); if (w > 0) tmo(() => P("cp" + dt, [document.visibilityState, lagMax, Math.round(srvNow() - rel - dt)]), w); }'''

SEATINFO = '''const seatInfo = async () => { try { const q = await post("queryOrder/queryMyOrderNoComplete", { _json_att: "" }, { ms: 4000, tag: "S" }); const l = (q.j && q.j.data && q.j.data.orderDBList) || [];
P("seatInfo", l.map(o => ({ train: o.train_code_page || o.station_train_code || null, deadline: o.pay_limit_time || null, tickets: (o.tickets || []).map(t => [t.coach_name, t.seat_name, t.seat_type_name].filter(Boolean).join(" ")), keys: (o.tickets && o.tickets[0]) ? Object.keys(o.tickets[0]).slice(0, 40) : null }))); } catch (e) {} };
const book = async (pick, at) => {'''

NET = '''try { const rs = performance.getEntriesByType("resource").filter(e => e.name.indexOf("/otn/") >= 0), pr = {}; rs.forEach(e => { const k = e.nextHopProtocol || "?"; pr[k] = (pr[k] || 0) + 1; }); const qd = rs.map(e => Math.round(e.requestStart - e.startTime)).filter(v => v > 0).sort((a, b) => b - a); P("net", { proto: pr, n: rs.length, queuedTop3Ms: qd.slice(0, 3) }); } catch (e) {}
P("spikes", sp);'''

for leg in LEGS:
    s = open(f"{SRC}/{leg}.js", encoding="utf-8").read()
    # config
    s = rep(s, 'MODE: "nopp", PAR_QC: 0,', 'MODE: "nopp", PAR_QC: 1, TICK_WORKER: 1, SOLD_RETRIES: 1,')
    s = rep(s, 'second: "1A1B"', 'second: "1D1F"', 1) if 'second: "1A1B"' in s else s
    # worker-backed timers
    s = rep(s, 'const sleep = ms => new Promise(r => setTimeout(r, ms));', TICK)
    s = rep(s, 'const sleepW = ms => new Promise(r => { const id = setTimeout(r, ms); wake = () => { clearTimeout(id); r(); }; });',
               'const sleepW = ms => new Promise(r => { const cancel = tmo(r, ms); wake = () => { cancel(); r(); }; });')
    s = rep(s, 'window.__running = false;\n}', 'if (TW) { try { TW.terminate(); } catch (e) {} } window.__running = false;\n}')
    # diagnostics
    s = rep(s, 'const TOKRE =', VIS + '\nconst TOKRE =')
    s = rep(s, 'const srvNow = () => now() + offMs;', CP)
    s = rep(s, 'const ST = { ok: 0,', 'const plog = []; const ST = { ok: 0,')
    s = rep(s, 'ST.ok++; ST.lat.push(now() - t1);', 'ST.ok++; ST.lat.push(now() - t1); if (plog.length < 90) plog.push([rel ? Math.round(t1 + offMs - rel) : t1 - t0, now() - t1]);')
    s = rep(s, 'if (e && e.name === "AbortError") ST.abort++;', 'if (e && e.name === "AbortError") { ST.abort++; if (plog.length < 90) plog.push([rel ? Math.round(t1 + offMs - rel) : t1 - t0, "abort"]); }')
    s = rep(s, 'lap("pick" + at); P("pick" + at,', 'P("pollLog" + at, plog); lap("pick" + at); P("pick" + at,')
    s = rep(s, 'P("spikes", sp);', NET)
    # parallel getQueueCount: serial fallback if the parallel reply is not a clean success
    s = rep(s, 'let cnt = await (cntP || qcCall());', 'const parUsed = !!cntP; let cnt = await (cntP || qcCall());')
    s = rep(s, 'qa < C.QC_BUSY_RETRIES && (!cnt || (cnt.j && !cnt.j.status && cls(JSON.stringify(cnt.j.messages || "")) === 1))',
               'qa < C.QC_BUSY_RETRIES + (parUsed ? 1 : 0) && (!cnt || (cnt.j && !cnt.j.status && (cls(JSON.stringify(cnt.j.messages || "")) === 1 || (parUsed && !qa))))')
    # queue fail "not enough tickets": allow SOLD_RETRIES live re-check of the same train/class before banning it
    s = rep(s, 'ex: so ? key : null, same: so ? null : key,', 'ex: so && !C.SOLD_RETRIES ? key : null, same: so ? null : key, sold: so && C.SOLD_RETRIES ? key : null,', 3)
    s = rep(s, 'const bad = [], sameN = {};', 'const bad = [], sameN = {}, soldN = {};')
    s = rep(s, 'else if (r.ex) bad.push(r.ex);', 'else if (r.ex) bad.push(r.ex);\nif (r.sold) { soldN[r.sold] = (soldN[r.sold] || 0) + 1; if (soldN[r.sold] > C.SOLD_RETRIES) bad.push(r.sold); }')
    # read-only seat report after an order exists (user rule: second class D+F is checked by the user; script never cancels)
    s = rep(s, 'const book = async (pick, at) => {', SEATINFO)
    s = rep(s, 'if (gotOrd && !gotId) {', 'if (gotOrd && !gotId) { await seatInfo();')
    s = rep(s, 'if (gotId) { P("orderId", gotId);', 'if (gotId) { await seatInfo(); P("orderId", gotId);')
    s = rep(s, 'if (fin && fin.k === "order") {', 'if (fin && fin.k === "order") { await seatInfo();')
    open(f"{DST}/{leg}_v9b.js", "w", encoding="utf-8").write(s)
print("ok")
