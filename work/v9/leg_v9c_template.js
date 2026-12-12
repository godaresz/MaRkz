window.__run = (async () => {
if (window.__running) return "already running";
const SS = sessionStorage, now = () => Date.now(), CP = "confirmPassenger/";
/*TASKHERE*/
const C = Object.assign({
SEAT: { first: "M", second: "O" }, CHOOSE: { first: "1A1C", second: "1D1F" },
POLL_MAX_MS: 90000, POLL_TMO_MS: 6000, PRIO_LOW: 0, POLL_TAIL_AFTER_MS: 45000, POLL_TAIL_STAGGER_MS: 500, PRE_MS: 20000, PRE_STEP_MS: 1300, BLOCK_PAUSE_MS: 3000, BLOCK_MAX: 5, BASE_LATE_TRIES: 6, BASE_LATE_MS: 700, PP_RETRY_MS: 20000, LEAD_MS: 300, WARM_MS: 2500, STAGGER_MS: 150, MAX_INFLIGHT: 4, SLOW_AFTER_MS: 8000, SLOW_STAGGER_MS: 400,
WAIT_FIRST_MS: 250, WAIT_MS: 500, WAIT_CALL_MS: 3000, WAIT_MAX_MS: 60000, CACHE_REFRESH_MS: 120000, CACHE_MAX_MS: 240000,
MODE: "nopp", PAR_QC: 1, TICK_WORKER: 1, SOLD_RETRIES: 1, SUB_HEDGE_MS: 0, INIT_HEDGE_MS: 0, QC_BUSY_RETRIES: 2, QC_BUSY_MS: 400, SUB_BUSY_RETRIES: 1, SUB_BUSY_MS: 300, CST_MS: 1500, PAR_GATE: 1, EARLY_C0: 1, HEDGE_MS: 1800, PP_MAX_MS: 8000, QC_MAX_MS: 8000,
SOFT_MS: 4000, HARD_MS: 11000, CONF_HARD_MS: 15000, ORDER_CHK_MS: 3000, FINAL_CHK_MS: 8000, INIT_MAX_MS: 12000, INIT_FIRST_MS: 7000, ATTEMPTS: 5, SAME_RETRIES: 2, DRY: true
}, TASK);
const CK = "API_CONF_" + C.DATE + C.FROM[0] + C.TO[0], prev = +SS.getItem(CK) || 0;
if (!C.DRY && prev && now() - prev < 36e5) return "REFUSED: confirm already sent " + new Date(prev).toISOString() + ". Check 12306 My Orders. Override: sessionStorage.removeItem('" + CK + "')";
const MODE = ["nopp", "seq", "early"].includes(C.MODE) ? C.MODE : "nopp";
window.__running = true;
const out = {}, P = (k, v) => { out[k] = v; try { SS.setItem("API_LOG", JSON.stringify(out)); } catch (e) {} };
P("mode", MODE + " vC prioLow=" + C.PRIO_LOW + " parQC=" + C.PAR_QC + " subHedge=" + C.SUB_HEDGE_MS + " initHedge=" + C.INIT_HEDGE_MS + " qcBusyRetries=" + C.QC_BUSY_RETRIES);
let lagMax = 0, lagAt = now(); const lagId = setInterval(() => { const n = now(); lagMax = Math.max(lagMax, n - lagAt - 250); lagAt = n; }, 250);
const H = { "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8", "X-Requested-With": "XMLHttpRequest" };
try { performance.setResourceTimingBufferSize(2000); performance.clearResourceTimings(); } catch (e) {}
const U = "https://kyfw.12306.cn/otn/", TM = {}, t0 = now(), lap = k => P("ms_" + k, now() - t0);
const vlog = []; const visLog = () => { if (vlog.length < 40) vlog.push([now() - t0, document.visibilityState]); P("vis", vlog); }; document.addEventListener("visibilitychange", visLog); visLog();
const TOKRE = /globalRepeatSubmitToken\s*=\s*'([^']+)'/;
const post = async (p, o, x = {}) => {
const k = p.split("/").pop() + (x.tag || ""), m = f => { (TM[k] = TM[k] || {})[f] = now() - t0; out.timing = TM; }; let sig = x.sig, id; m("s");
if (x.ms) { const ac = new AbortController(); let ext = 0; sig = ac.signal; const arm = ms => setTimeout(() => { if (x.hold && x.hold() && !ext++ && ms < C.INIT_MAX_MS) id = arm(C.INIT_MAX_MS - ms); else ac.abort(); }, ms); id = arm(x.ms); }
try {
const r = await fetch(U + p, { method: "POST", credentials: "include", headers: H, body: new URLSearchParams(o).toString(), priority: "high", signal: sig });
m("h"); let t = "", fired = 0;
if (x.tok && r.body && r.body.getReader) {
const rd = r.body.getReader(), dec = new TextDecoder();
for (;;) { const c = await rd.read(); if (c.done) break; t += dec.decode(c.value, { stream: true }); if (!fired) { const g = TOKRE.exec(t); if (g) { fired = 1; m("tok"); x.tok(g[1]); } } }
} else t = await r.text();
m("r"); let j = null; try { j = JSON.parse(t); } catch (e) {}
return { status: r.status, j, t };
} finally { clearTimeout(id); }
};
let TW = null; const twMap = new Map(); let twId = 0;
if (C.TICK_WORKER) { try { const wu = URL.createObjectURL(new Blob(["onmessage=e=>{const d=e.data;setTimeout(()=>postMessage(d.id),d.ms)}"], { type: "text/javascript" })); TW = new Worker(wu); TW.onmessage = e => { const f = twMap.get(e.data); if (f) f(); }; TW.onerror = () => { TW = null; }; P("tickWorker", "on"); } catch (e) { TW = null; P("tickWorker", "off " + String(e).slice(0, 60)); } }
const tmo = (f, ms) => { let d = 0; const go = () => { if (!d) { d = 1; clearTimeout(a); twMap.delete(id); f(); } }; const id = ++twId, a = setTimeout(go, ms); if (TW) { twMap.set(id, go); try { TW.postMessage({ id, ms }); } catch (e) {} } return () => { d = 1; clearTimeout(a); twMap.delete(id); }; };
const sleep = ms => new Promise(r => tmo(r, ms));
const race = (pr, ms) => new Promise(res => { const id = setTimeout(() => res(null), ms); pr.then(x => { clearTimeout(id); res({ x }); }, e => { clearTimeout(id); res({ e }); }); });
const gmtDate = new Date(...C.DATE.split("-").map((v, i) => i == 1 ? v - 1 : +v)).toDateString() + " 00:00:00 GMT+0800 (China Standard Time)";
const todayBJ = new Date(now() + 288e5).toISOString().slice(0, 10);
const okv = v => /^\d+$/.test(v) ? +v >= C.NAMES.length : v === "有";
const cls = m => /未完成|未处理|unfinished|not complete/i.test(m) ? 2 : /繁忙|稍后|系统忙|网络可能存在问题|重试一下|过于频繁|busy/i.test(m) ? 1 : 0;
function grab(src, key) {
const m = new RegExp(key + "\\s*=\\s*").exec(src); if (!m) return null;
let j = m.index + m[0].length; while (j < src.length && /\s/.test(src[j])) j++; if (src[j] !== "{") return null; let d = 0, q = null, esc = false;
for (let k = j; k < src.length; k++) {
const c = src[k];
if (q) { if (esc) esc = false; else if (c === "\\") esc = true; else if (c === q) q = null; continue; }
if (c === "'" || c === '"') { q = c; continue; }
if (c === "{") d++; else if (c === "}" && --d === 0) return src.slice(j, k + 1);
}
return null;
}
const hedge = (p, o, tag, ok, ms) => new Promise(res => {
let done = 0, n = 0, bad = 0, h, d; const acs = [];
const end = v => { if (done) return; done = 1; acs.forEach(a => a.abort()); clearTimeout(h); clearTimeout(d); res(v); };
const fail = () => { if (++bad >= n) { if (n < 2) one(); else end(null); } };
const one = () => { if (done || n >= 2) return; const ac = new AbortController(); acs.push(ac); post(p, o, { sig: ac.signal, tag: tag + (n++ ? "H" : "") }).then(r => ok(r) ? end(r) : fail(), fail); };
h = setTimeout(one, C.HEDGE_MS); d = setTimeout(() => end(null), ms); one();
});
const getPP = (tok, tag) => hedge(CP + "getPassengerDTOs", { _json_att: "", REPEAT_SUBMIT_TOKEN: tok }, tag,
r => { const l = r.j && r.j.data && r.j.data.normal_passengers; return l && l.length; }, C.PP_MAX_MS).then(r => r && r.j.data.normal_passengers);
const build = (all, sc) => {
const ps = [], un = [];
for (const n of C.NAMES) {
const hit = all.filter(p => { const nm = p.passenger_name || "", st = nm.replace(/\.+$/, ""); return nm === n || (st.length >= 4 && n.startsWith(st)); });
if (hit.length === 1 && !ps.includes(hit[0])) ps.push(hit[0]); else un.push(n + " (" + hit.length + ")");
}
return { ok: !un.length, un, pts: ps.map(p => [sc, 0, 1, p.passenger_name, p.passenger_id_type_code, p.passenger_id_no, p.mobile_no || "", "N", p.allEncStr].join(",")).join("_") + "_",
old: ps.map(p => [p.passenger_name, p.passenger_id_type_code, p.passenger_id_no, 1].join(",")).join("_") + "_" };
};
const ids = d => d ? (d.orderDBList || []).map(o => o.sequence_no || JSON.stringify(o).slice(0, 60)).concat(d.orderCacheDTO && d.orderCacheDTO.status !== 3 && d.orderCacheDTO.waitTime !== -2 ? ["cache"] : []) : [];
let base = null, oc = 0;
const probe = ms => post("queryOrder/queryMyOrderNoComplete", { _json_att: "" }, { ms, tag: "O" + (++oc) }).then(r => r.j && r.j.status ? ids(r.j.data) : null, () => null);
const baseP = (async () => {
for (let i = 0; i < 2; i++) { const l = await probe(C.ORDER_CHK_MS); if (l) { base = l; P("baselineOrders", l); if (l.length) P("WARN", "unfinished order exists"); return; } await sleep(400); }
P("baselineOrders", "unknown");
})();
const lateP = baseP.then(async () => { for (let i = 0; i < C.BASE_LATE_TRIES && base === null && !confSent; i++) { await sleep(C.BASE_LATE_MS); if (base !== null || confSent) return; const l = await probe(C.ORDER_CHK_MS); if (l && base === null && !confSent) { base = l; P("baselineOrders", l); P("baselineLate", i + 1); if (l.length) P("WARN", "unfinished order exists"); return; } } }).catch(() => {});

const newOrder = async ms => { await baseP; if (base === null && !confSent) await lateP; const l = await probe(ms || C.ORDER_CHK_MS); return l === null ? null : base === null ? l.length > 0 : l.some(i => !base.includes(i)); };
const cst = async cm => { try { const q = await post("queryOrder/queryMyOrderNoComplete", { _json_att: "" }, { ms: 2500, tag: "C" }); const d = q.j && q.j.status && q.j.data; if (!d) return null;
if ((d.orderDBList || []).some(o => !(base || []).includes(o.sequence_no || JSON.stringify(o).slice(0, 60)))) return { k: "order" };
const c = d.orderCacheDTO; if (!c) return { k: "none" };
if ((c.status === 3 || c.waitTime === -2) && String(c.modifyTime || c.requestTime) !== cm) return { k: "fail", m: (c.message && c.message.message) || "queue failed" };
return { k: "pending", cm: String(c.modifyTime || c.requestTime) }; } catch (e) { return null; } };
const ordTxt = ex => ex === true ? "an order EXISTS" : ex === false ? "no order found" : "order state UNKNOWN";
const oErr = (n, ex) => { const e = new Error(n + ": " + ordTxt(ex) + ", not resending. CHECK My Orders"); e.ord = 1; return e; };
const dual = (p, o, hg, ac, name) => new Promise(res => {
let n = 0, bad = 0, done = 0, h, last; const acs = [ac];
const end = (v, w) => { if (done) return; done = 1; clearTimeout(h); res(v); acs.forEach(a => { if (a !== w) a.abort(); }); };
const go = a => { n++; post(p, o, { sig: a.signal, tag: a === ac ? "" : "H" }).then(x => { if (x.j) end({ x }, a); else { last = { x }; if (++bad >= n) end(last, a); } }, e => { last = { e }; if (++bad >= n) end(last, a); }); };
ac.signal.addEventListener("abort", () => { done = 1; clearTimeout(h); acs.forEach(a => a.abort()); });
h = setTimeout(() => { if (done) return; const a2 = new AbortController(); acs.push(a2); P("hedge_" + name, now() - t0); go(a2); }, hg);
go(ac);
});
const ni = async (name, p, o, canRetry, hard = C.HARD_MS, hg = 0) => {
for (let a = 0; ; a++) {
const ac = new AbortController(); let fl; const fp = new Promise(r => { fl = r; });
const pr = hg && !a ? dual(p, o, hg, ac, name) : post(p, o, { sig: ac.signal, tag: a ? "R" : "" }).then(x => ({ x }), e => ({ e }));
const st = setTimeout(() => { P("slow_" + name, now() - t0); newOrder().then(v => { if (v) fl({ ord: 1 }); }, () => {}); }, C.SOFT_MS);
const r = await race(Promise.race([pr, fp]), hard); clearTimeout(st); const v = r && r.x;
if (v && v.x) return v.x;
ac.abort(); if (v && v.ord) throw oErr(name, true);
const ex = confSent || name === "confirmSingleForQueue" ? await newOrder(C.FINAL_CHK_MS) : false; if (ex !== false) throw oErr(name, ex);
if (!canRetry || a) throw new Error(name + " timeout/error, no order found");
P("retry_" + name, now() - t0);
}
};
let confSent = false;
try {
const rel = C.RELEASE_Z ? Date.parse(C.RELEASE_Z) : 0;
let QPATH = "leftTicket/queryG"; const QURL = () => U + QPATH + "?leftTicketDTO.train_date=" + C.DATE + "&leftTicketDTO.from_station=" + C.FROM[0] + "&leftTicketDTO.to_station=" + C.TO[0] + "&purpose_codes=ADULT";
let cache = null, cacheAt = 0, tryAt = 0, ppBusy = null;
const refresh = () => { tryAt = now(); return ppBusy = getPP("", "pp0").then(l => { if (l) { cache = l; cacheAt = now(); } P("prefetch", l ? l.length : "fail"); }).catch(() => {}).then(() => { ppBusy = null; }); };
refresh();
let offLo = -Infinity, offHi = Infinity, offMs = 0, samples = 0;
const srvNow = () => now() + offMs;
if (rel) for (const dt of [-60000, -10000, 0, 5000, 15000, 30000]) { const w = rel + dt - srvNow(); if (w > 0) tmo(() => P("cp" + dt, [document.visibilityState, lagMax, Math.round(srvNow() - rel - dt)]), w); }
const note = (t1, t2, resp) => {
try {
const s = Date.parse(resp.headers.get("date")); if (!(s > 0)) return;
const age = (+resp.headers.get("age") || 0) * 1000, mid = (t1 + t2) / 2, lo = s + age - mid, hi = lo + 1000;
if (Math.max(offLo, lo) < Math.min(offHi, hi)) { offLo = Math.max(offLo, lo); offHi = Math.min(offHi, hi); } else { offLo = lo; offHi = hi; }
offMs = (offLo + offHi) / 2; samples++;
} catch (e) {}
};
const scan = (q, ex) => {
const rows = ((q.data && q.data.result) || []).map(s => s.split("|"));
for (const t of C.TRAINS) {
const f = rows.find(x => x[3] === t && x[0] && x[11] === "Y" && x[6] === C.FROM[0] && x[7] === C.TO[0]); if (!f) continue;
for (const c of C.CLASS_ORDER) if (!ex.includes(t + c) && okv(c === "first" ? f[31] : f[30])) return { f, c };
}
return null;
};
const findPick = async (ex, at) => {
const plog = []; const ST = { ok: 0, abort: 0, http: 0, bad: 0, nodata: 0, lat: [] }; let pick = null, polls = 0, inflight = 0, slow = 1, hardErr = 0, blocked = false, pickAt = 0, qerr = 0, wake = () => {}; const live = new Set();
const sleepW = ms => new Promise(r => { const cancel = tmo(r, ms); wake = () => { cancel(); r(); }; });
const bump = s => { if (!pick) { P("queryErr", [++qerr, s]); slow = Math.min(8, slow * 2); } };
const fire = async () => {
polls++; inflight++;
const ac = new AbortController(); live.add(ac); const tm = setTimeout(() => ac.abort(), C.POLL_TMO_MS), t1 = now();
try {
const resp = await fetch(QURL(), C.PRIO_LOW ? { credentials: "include", cache: "no-store", priority: "low", signal: ac.signal } : { credentials: "include", cache: "no-store", signal: ac.signal });
note(t1, now(), resp);
if (resp.status && (resp.status < 200 || resp.status >= 300)) { if (!pick) ST.http++; bump("HTTP " + resp.status); if ((resp.status === 403 || resp.status === 429) && ++hardErr >= 6) { blocked = true; wake(); } return; }
let q; try { q = await resp.json(); } catch (e) { if (!pick) ST.bad++; bump(String(e)); return; }
hardErr = 0; slow = Math.max(1, slow / 2);
if (pick) return;
ST.ok++; ST.lat.push(now() - t1); if (plog.length < 90) plog.push([rel ? Math.round(t1 + offMs - rel) : t1 - t0, now() - t1]);
if (q && !(q.data && q.data.result)) { ST.nodata++; if (ST.nodata <= 3) P("noData" + at, [q.status, q.c_url || null, String(q.messages || "").slice(0, 60), now() - t0]);
if (q.status === false && typeof q.c_url === "string" && /^leftTicket\/query[A-Za-z]*$/.test(q.c_url) && q.c_url !== QPATH) { P("cUrl", [QPATH, q.c_url]); QPATH = q.c_url; } }
const f = scan(q || {}, ex);
if (f) { pick = f; pickAt = rel ? srvNow() - rel : 0; P("inflightAtPick" + at, [inflight, live.size]); try { P("pickHdr" + at, [now() - t1, resp.headers.get("date"), resp.headers.get("age"), Math.round(offMs), offHi - offLo]); } catch (e) {} for (const a of live) a.abort(); wake(); }
} catch (e) { if (!pick) { if (e && e.name === "AbortError") { ST.abort++; if (plog.length < 90) plog.push([rel ? Math.round(t1 + offMs - rel) : t1 - t0, "abort"]); } P("queryErr", [++qerr, String(e)]); } }
finally { clearTimeout(tm); live.delete(ac); inflight--; }
};
if (!at && rel && rel - now() > -2000) {
let warmN = 0, preAt = 0;
while (!pick && srvNow() < rel - C.LEAD_MS - 150) {
const left = rel - srvNow();
if (!ppBusy && left > 8000 && now() - tryAt > (cache ? C.CACHE_REFRESH_MS : C.PP_RETRY_MS)) refresh();
if (warmN < 6 || left < C.WARM_MS) { warmN++; if (inflight < C.MAX_INFLIGHT) fire(); await sleep(300); } else { if (left < C.PRE_MS && now() - preAt > C.PRE_STEP_MS && inflight < C.MAX_INFLIGHT) { preAt = now(); fire(); } await sleep(Math.max(10, Math.min(250, left - C.WARM_MS))); }
}
if (ppBusy) { const w = rel - srvNow() - C.LEAD_MS; if (w > 0) await race(ppBusy, Math.min(2500, w)); }
while (!pick && srvNow() < rel - C.LEAD_MS) await sleep(10);
}
const tp = now(), dl = tp + C.POLL_MAX_MS;
let blk = 0;
while (!pick && now() < dl) {
if (blocked) { if (++blk > C.BLOCK_MAX) break; P("blockedPause" + at, [blk, now() - t0]); await sleep(C.BLOCK_PAUSE_MS * blk); blocked = false; hardErr = 0; continue; }
const el = now() - tp, tail = el > C.POLL_TAIL_AFTER_MS;
if (inflight < (slow > 1 ? 1 : tail ? 2 : C.MAX_INFLIGHT)) fire();
await sleepW((tail ? C.POLL_TAIL_STAGGER_MS : el > C.SLOW_AFTER_MS ? C.SLOW_STAGGER_MS : C.STAGGER_MS) * slow);
}
for (const a of live) a.abort();
const sl2 = ST.lat.slice().sort((a, b) => a - b); P("pollStats" + at, { polls, ok: ST.ok, abort: ST.abort, http: ST.http, bad: ST.bad, nodata: ST.nodata, latMin: sl2[0], latMed: sl2[sl2.length >> 1], latMax: sl2[sl2.length - 1], tmo: C.POLL_TMO_MS });
P("pollLog" + at, plog); lap("pick" + at); P("pick" + at, pick ? [pick.f[3], pick.c, pick.f[31], pick.f[30], polls, rel ? Math.round(pickAt) : null, samples] : { none: 1, polls, blocked });
return pick;
};
const seatInfo = async () => { try { const q = await post("queryOrder/queryMyOrderNoComplete", { _json_att: "" }, { ms: 4000, tag: "S" }); const l = (q.j && q.j.data && q.j.data.orderDBList) || [];
P("seatInfo", l.map(o => ({ train: o.train_code_page || o.station_train_code || null, deadline: o.pay_limit_time || null, tickets: (o.tickets || []).map(t => [t.coach_name, t.seat_name, t.seat_type_name].filter(Boolean).join(" ")), keys: (o.tickets && o.tickets[0]) ? Object.keys(o.tickets[0]).slice(0, 40) : null }))); } catch (e) {} };
const book = async (pick, at) => {
const sc = C.SEAT[pick.c], key = pick.f[3] + pick.c;
const bail = (why, m, k, same) => { m = typeof m === "string" ? m : JSON.stringify(m || ""); k = k === undefined ? cls(m) : k; P("fail" + at, why + " " + m); return { retry: k < 2, ex: k || same ? null : key, same: same && k < 2 ? key : null, why: why + " " + m }; };
let chkP = null, token, F, R, use, d, okc = false, lost = true, c0P = null, cntP = null;
const settle = async p => { try { await p; } catch (e) { if (e.ord) throw e; } };
try {
let secret = pick.f[0]; try { secret = decodeURIComponent(secret); } catch (e) {}
const subF = hg => ni("submitOrderRequest", "leftTicket/submitOrderRequest", { secretStr: secret, train_date: C.DATE, back_train_date: todayBJ,
tour_flag: "dc", purpose_codes: "ADULT", query_from_station_name: C.FROM[1], query_to_station_name: C.TO[1], undefined: "" }, true, C.HARD_MS, hg);
let sub = await subF(C.SUB_HEDGE_MS);
for (let sa = 0; sa < C.SUB_BUSY_RETRIES && sub.j && !sub.j.status && cls(JSON.stringify(sub.j.messages || "")) === 1; sa++) {
P("subRetry" + at + "_" + sa, [sub.j.messages, now() - t0]); await sleep(C.SUB_BUSY_MS); sub = await subF(0);
}
if (!(sub.j && sub.j.status)) return bail("submitOrderRequest refused", sub.j ? sub.j.messages : sub.t.slice(0, 80), undefined, !sub.j);
const chkOf = (b, tok) => ni("checkOrderInfo", CP + "checkOrderInfo", { cancel_flag: 2, bed_level_order_num: "000000000000000000000000000000", passengerTicketStr: b.pts,
oldPassengerStr: b.old, tour_flag: "dc", randCode: "", whatsSelect: 1, sessionId: "", sig: "", scene: "nc_login", _json_att: "", REPEAT_SUBMIT_TOKEN: tok }, true);
let started = null, fpP = null, early = null;
const launch = tok => {
if (started) return; started = tok;
if (MODE !== "seq" && cache && now() - cacheAt < C.CACHE_MAX_MS) { early = build(cache, sc); if (early.ok) { chkP = chkOf(early, tok); chkP.catch(() => {}); P("earlyCheck", "sent " + (now() - t0)); } else P("earlyCheck", "cache unmatched"); }
else P("earlyCheck", MODE === "seq" ? "off (seq)" : cache ? "cache stale" : "no cache");
if (MODE === "early" || !chkP) fpP = getPP(tok, "pp");
};
const qcCall = () => hedge(CP + "getQueueCount", { train_date: gmtDate, train_no: R.train_no, stationTrainCode: R.station_train_code, seatType: sc,
fromStationTelecode: R.from_station_telecode || R.from_station, toStationTelecode: R.to_station_telecode || R.to_station, leftTicket: R.ypInfoDetail,
purpose_codes: "00", train_location: F.train_location, _json_att: "", REPEAT_SUBMIT_TOKEN: token }, "qc", r => !!r.j, C.QC_MAX_MS);
let init = null, initE = "";
try { init = await post(CP + "initDc", { _json_att: "" }, { tok: launch, ms: C.INIT_FIRST_MS, hold: () => !!started, tag: "" }); } catch (e) { initE = String(e); P("initErr" + at, initE); }
if (init) { const g = TOKRE.exec(init.t); if (g) launch(g[1]); }
token = started;
if (!init) { if (chkP) await settle(chkP); return bail("initDc no response", initE, 1, true); }
try { F = (new Function("return " + grab(init.t, "ticketInfoForPassengerForm")))(); } catch (e) { P("parseErr" + at, String(e)); }
if (!(F && F.queryLeftTicketRequestDTO && F.leftTicketStr && F.key_check_isChange !== undefined) || !token) {
const tt = init.t || ""; P("initDiag" + at, { st: init.status, len: tt.length, tok: !!token, hasF: tt.indexOf("ticketInfoForPassengerForm") >= 0, fNull: /ticketInfoForPassengerForm\s*=\s*null/.test(tt), title: ((/<title>([^<]{0,60})/.exec(tt) || [])[1] || "") });
if (chkP) await settle(chkP); return bail("initDc page unusable (logged out?)", "", 1, true); }
R = F.queryLeftTicketRequestDTO;
if (!C.DRY && C.EARLY_C0 && !c0P) c0P = baseP.then(() => cst(""));
if (C.PAR_QC && chkP) { cntP = qcCall(); P("parQC", now() - t0); if (!C.DRY) c0P = baseP.then(() => cst("")); }
const fresh = fpP ? await fpP : null, fb = fresh ? build(fresh, sc) : null;
if (fb && !fb.ok) { if (chkP) await settle(chkP); return bail("passenger names unmatched", fb.un, 2); }
let chk;
if (chkP && MODE === "early") {
if (!fb || (fb.pts === early.pts && fb.old === early.old)) { use = early; P("earlyResult", fb ? "validated" : "unvalidated"); chk = await chkP; }
else { P("earlyResult", "mismatch: redo"); await settle(chkP); use = fb; chk = await chkOf(fb, token); }
} else if (chkP) {
chk = await chkP; use = early;
if (!(chk.j && chk.j.data && chk.j.data.submitStatus)) {
const fl = await getPP(token, "ppF"), nb = fl ? build(fl, sc) : null;
if (nb && !nb.ok) return bail("passenger names unmatched", nb.un, 2);
if (nb && (nb.pts !== early.pts || nb.old !== early.old)) { P("earlyResult", "rejected: redo with fresh"); use = nb; chk = await chkOf(nb, token); }
else P("earlyResult", nb ? "rejected, fresh list identical" : "rejected, fresh list unavailable");
} else P("earlyResult", "validated by server");
} else { if (!fb) return bail("passenger list fetch failed", "", 1); use = fb; chk = await chkOf(fb, token); }
d = (chk.j && chk.j.data) || {};
P("checkOrderInfo" + at, [d.submitStatus, d.errMsg, d.canChooseSeats, d.ifShowPassCode]);
if (!d.submitStatus) { const cm1 = d.errMsg || (chk.j && chk.j.messages) || (chk.j ? "" : chk.t.slice(0, 80)); return bail("checkOrderInfo refused (sold out?)", cm1, undefined, !chk.j || !cm1 || /token|重复提交|重新|登录/i.test(JSON.stringify(cm1))); }
if (!C.DRY && !c0P) c0P = baseP.then(() => cst(""));
const parUsed = !!cntP; let cnt = await (cntP || qcCall());
// getQueueCount is a read-only query (creates no order): on a transient busy reply or no reply, wait and ask again on the same token.
// With PAR_QC the first call may have raced checkOrderInfo; this retry runs after checkOrderInfo has returned (serialised).
for (let qa = 0; qa < C.QC_BUSY_RETRIES + (parUsed ? 1 : 0) && (!cnt || (cnt.j && !cnt.j.status && (cls(JSON.stringify(cnt.j.messages || "")) === 1 || (parUsed && !qa)))); qa++) {
P("qcRetry" + at + "_" + qa, [cnt ? cnt.j.messages : "no reply", now() - t0]); await sleep(C.QC_BUSY_MS); cnt = await qcCall();
}
lap("getQueueCount" + at);
if (!cnt) return bail("getQueueCount no reply", "", 1);
const qd = cnt.j.data || {}; P("getQueueCount" + at, [qd.ticket, qd.count, qd.op_2]);
{ if (!cnt.j.status) { const qm = cnt.j.messages || ""; return bail("getQueueCount refused", qm, undefined, !qm.length || /token|重复提交|重新|登录/i.test(JSON.stringify(qm))); } }
if (qd.op_2 === "true") return bail("queue longer than seats left", "", 0);
} catch (e) { if (e.ord) throw e; return bail("error", String(e), 1); }
if (C.DRY) { P("done", "DRY: stopped before confirmSingleForQueue"); return {}; }
const c0 = c0P ? await c0P : await cst(""); lap("preConfirm" + at); const cm0 = c0 && c0.k !== "none" ? (c0.cm || "stale") : "";
confSent = true; SS.setItem(CK, String(now()));
const choose = d.canChooseSeats === "Y" ? C.CHOOSE[pick.c] : ""; P("sending" + at, "confirmSingleForQueue choose=" + choose);
try {
const cf = await ni("confirmSingleForQueue", CP + "confirmSingleForQueue", { passengerTicketStr: use.pts, oldPassengerStr: use.old, randCode: "", purpose_codes: "00",
key_check_isChange: F.key_check_isChange, leftTicketStr: F.leftTicketStr, train_location: F.train_location, choose_seats: choose, seatDetailType: "000",
is_jy: "N", is_cj: "Y", encryptedData: "", whatsSelect: 1, roomType: "00", dwAll: "N", _json_att: "", REPEAT_SUBMIT_TOKEN: token }, false, C.CONF_HARD_MS);
lap("confirm" + at); P("confirm" + at, cf.j ? [cf.j.status, cf.j.messages, cf.j.data] : cf.t.slice(0, 150));
lost = !cf.j; okc = !!(cf.j && cf.j.status && cf.j.data && cf.j.data.submitStatus);
} catch (e) { P("confirmErr", String(e)); }
let cstP = null, cstRes = null, lastCst = now(), gotOrd = 0, cfail = null, gotId = null, noOrder = 0, firstNo = 0, lastW = 0, errs = 0, lastWt = null, wmsg = null; const tw = now(), lim = okc || lost ? C.WAIT_MAX_MS : 8000;
for (let i = 0; i < 200 && now() - tw < lim; i++) {
await sleep(i ? Math.max(0, C.WAIT_MS - (now() - lastW)) : C.WAIT_FIRST_MS); lastW = now();
let w; try { w = await post(CP + "queryOrderWaitTime", { random: now(), tourFlag: "dc", _json_att: "", REPEAT_SUBMIT_TOKEN: token }, { ms: C.WAIT_CALL_MS }); }
catch (e) { if (++errs >= 40) break; continue; }
if (C.CST_MS <= 0 && i % 4 === 3) { const s2 = await cst(cm0); if (s2 && s2.k === "order") { gotOrd = 1; break; } if (s2 && s2.k === "fail") { cfail = s2.m; break; } }
const wd = (w.j && w.j.data) || {}; lastWt = wd.waitTime; if (i < 8) P("w" + at + "_" + i, [now() - t0, wd.waitTime, !!wd.orderId, wd.msg || wd.errorcode]);
if (wd.orderId) { gotId = wd.orderId; lap("orderId"); break; }
if (C.CST_MS > 0) {
if (cstRes) { const s2 = cstRes; cstRes = null; if (s2.k === "order") { gotOrd = 1; break; } if (s2.k === "fail") { cfail = s2.m; break; } }
if (!cstP && now() - lastCst >= C.CST_MS) { lastCst = now(); cstP = cst(cm0).then(r => { cstRes = r; cstP = null; }); }
}
if (wd.msg || wd.errorcode) { wmsg = wd.msg || wd.errorcode; break; }
if (wd.waitTime === -1) { if (!firstNo) firstNo = now(); if (++noOrder >= 2 && now() - firstNo >= 2500) break; }
if (wd.waitTime === -2 || wd.waitTime === -3) break;
}
if (cfail) { P("queueFail" + at, cfail); const so = /票|sold|不足/.test(cfail); return { retry: true, ex: so && !C.SOLD_RETRIES ? key : null, same: so ? null : key, sold: so && C.SOLD_RETRIES ? key : null, why: "queue failed after confirm: " + cfail }; }
if (gotOrd && !gotId) { await seatInfo(); P("done", "order found in My Orders (no orderId via wait API); order UNPAID: pay it yourself"); return {}; }
if (gotId) { await seatInfo(); P("orderId", gotId); P("note", "order UNPAID: pay it yourself in 12306 My Orders"); P("done", true); return {}; }
let fin = await cst(cm0); const tp = now(); P("pendingWatch", fin ? fin.k : "null");
while (fin && fin.k === "pending" && now() - tp < 45000) { await sleep(1000); fin = await cst(cm0) || fin; }
if (fin && fin.k === "order") { await seatInfo(); P("done", "order found in My Orders; order UNPAID: pay it yourself"); return {}; }
if (fin && fin.k === "fail") { P("queueFail" + at, fin.m); const so = /票|sold|不足/.test(fin.m); return { retry: true, ex: so && !C.SOLD_RETRIES ? key : null, same: so ? null : key, sold: so && C.SOLD_RETRIES ? key : null, why: "queue failed after confirm: " + fin.m }; }
if (fin && fin.k === "pending") { P("done", "queue STILL PROCESSING after 45 s extra watch; no retry (duplicate risk). CHECK 12306 My Orders NOW"); return {}; }
const ex = await newOrder(C.FINAL_CHK_MS);
if (ex === false) { let cf2 = null; try { const q = await post("queryOrder/queryMyOrderNoComplete", { _json_att: "" }, { ms: C.FINAL_CHK_MS, tag: "F" + at }); const cc = q.j && q.j.data && q.j.data.orderCacheDTO; if (cc && cc.status === 3) cf2 = (cc.message && cc.message.message) || "queue failed"; } catch (e) {}
if (cf2) { P("queueFail" + at, cf2); const so = /票|sold|不足/.test(cf2); return { retry: true, ex: so && !C.SOLD_RETRIES ? key : null, same: so ? null : key, sold: so && C.SOLD_RETRIES ? key : null, why: "queue failed after confirm: " + cf2 }; } }
P("done", (okc ? "confirm accepted, no orderId (waitTime " + lastWt + ")" : "confirm reply NOT a clean success" + (wmsg ? " (" + wmsg + ")" : "")) + "; " + ordTxt(ex) + ". CHECK 12306 My Orders NOW (not resent)");
return {};
};
const bad = [], sameN = {}, soldN = {}; let last = "", gateP = null;
const gateOk = async () => { if (!gateP) return true; const ex = await gateP; gateP = null; if (ex !== false) { P("done", "after '" + last + "' " + ordTxt(ex) + ": CHECK 12306 My Orders; not retrying"); return false; } return true; };
for (let at = 0; at < C.ATTEMPTS; at++) {
const pick = await findPick(bad, at);
if (!(await gateOk())) break;
if (!pick) { P("done", at ? "retry found no other candidate; earlier failure: " + last : "no ticket found"); break; }
const r = await book(pick, at);
if (!r.retry) { if (r.why) P("done", "nothing booked: " + r.why); break; }
last = r.why;
if (at + 1 >= C.ATTEMPTS) { P("done", "nothing booked after " + (at + 1) + " attempts: " + last); break; }
if (C.PAR_GATE) gateP = newOrder(C.FINAL_CHK_MS); else { const ex = await newOrder(C.FINAL_CHK_MS); if (ex !== false) { P("done", "after '" + last + "' " + ordTxt(ex) + ": CHECK 12306 My Orders; not retrying"); break; } }
if (r.same) { sameN[r.same] = (sameN[r.same] || 0) + 1; if (sameN[r.same] > C.SAME_RETRIES) bad.push(r.same); } else if (r.ex) bad.push(r.ex);
if (r.sold) { soldN[r.sold] = (soldN[r.sold] || 0) + 1; if (soldN[r.sold] > C.SOLD_RETRIES) bad.push(r.sold); }
P("retrying", [at + 1, bad, sameN]);
}
} catch (e) { P("error", String(e)); if (!out.done) P("done", e && e.ord ? e.message : confSent ? "ERROR after confirm sent: CHECK 12306 My Orders (" + e + ")" : "error before confirm: " + e); }
finally {
if (!out.done) P("done", confSent ? "ended without result AFTER confirm sent: CHECK 12306 My Orders" : "ended, nothing booked");
const sp = {}; for (const k in TM) if (TM[k].r - TM[k].s >= 2500) sp[k] = TM[k].r - TM[k].s;
try { const rs = performance.getEntriesByType("resource").filter(e => e.name.indexOf("/otn/") >= 0), pr = {}; rs.forEach(e => { const k = e.nextHopProtocol || "?"; pr[k] = (pr[k] || 0) + 1; }); const qd = rs.map(e => Math.round(e.requestStart - e.startTime)).filter(v => v > 0).sort((a, b) => b - a); P("net", { proto: pr, n: rs.length, queuedTop3Ms: qd.slice(0, 3) }); const T0P = t0 - performance.timeOrigin, chain = /submitOrderRequest|initDc|checkOrderInfo|getQueueCount|confirmSingleForQueue|getPassengerDTOs/; P("netChain", rs.filter(e => chain.test(e.name)).map(e => [e.name.split("/").pop(), e.nextHopProtocol, Math.round(e.startTime - T0P), Math.round(e.domainLookupEnd - e.domainLookupStart), Math.round(e.connectEnd - e.connectStart), Math.round(e.requestStart - e.fetchStart), Math.round(e.responseStart - e.requestStart)])); } catch (e) {}
P("spikes", sp); clearInterval(lagId); P("lagMaxMs", lagMax); if (TW) { try { TW.terminate(); } catch (e) {} } window.__running = false;
}
})();
"started"
