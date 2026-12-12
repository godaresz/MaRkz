// Generator: builds leg_*_v13.js from the v12 files (exact-string patches; each must match exactly once).
const fs = require("fs");
const IN = "/home/claude/out/seniordev/v12/", OUT = "/home/claude/out/seniordev/v13/";
const legs = ["leg_1_C86", "leg_2_C441", "leg_3_C88", "leg_4_C396"];
const patches = [
// 1 constants
['POLL_MAX_MS: 25000,', 'POLL_MAX_MS: 60000, POLL_TMO_MS: 3000, POLL_TAIL_AFTER_MS: 25000, POLL_TAIL_STAGGER_MS: 1000, BLOCK_PAUSE_MS: 3000, PP_RETRY_MS: 20000,'],
['QC_BUSY_RETRIES: 2, QC_BUSY_MS: 400,', 'QC_BUSY_RETRIES: 2, QC_BUSY_MS: 400, SUB_BUSY_RETRIES: 1, SUB_BUSY_MS: 300, CST_MS: 1500, PAR_GATE: 1, EARLY_C0: 0,'],
['" v12 parQC="', '" v13 parQC="'],
// 2 wider "busy" classifier (transient messages must not exclude a train class)
['/繁忙|稍后|busy/i', '/繁忙|稍后|系统忙|网络可能存在问题|重试一下|过于频繁|busy/i'],
// 3 mutable query path (12306 answers {c_url, status:false} if the endpoint name changed)
['const QURL = U + "leftTicket/queryG?leftTicketDTO.train_date="', 'let QPATH = "leftTicket/queryG"; const QURL = () => U + QPATH + "?leftTicketDTO.train_date="'],
// 4 retry the passenger prefetch sooner when the cache is still empty
['now() - tryAt > C.CACHE_REFRESH_MS', 'now() - tryAt > (cache ? C.CACHE_REFRESH_MS : C.PP_RETRY_MS)'],
// 5 poll statistics + timeout knob
['let pick = null, polls = 0, inflight = 0,', 'const ST = { ok: 0, abort: 0, http: 0, bad: 0, nodata: 0, lat: [] }; let pick = null, polls = 0, inflight = 0,'],
['setTimeout(() => ac.abort(), 3000), t1 = now();', 'setTimeout(() => ac.abort(), C.POLL_TMO_MS), t1 = now();'],
['const resp = await fetch(QURL, {', 'const resp = await fetch(QURL(), {'],
['if (resp.status && (resp.status < 200 || resp.status >= 300)) { bump(', 'if (resp.status && (resp.status < 200 || resp.status >= 300)) { if (!pick) ST.http++; bump('],
['try { q = await resp.json(); } catch (e) { bump(String(e)); return; }', 'try { q = await resp.json(); } catch (e) { if (!pick) ST.bad++; bump(String(e)); return; }'],
['hardErr = 0; slow = Math.max(1, slow / 2);\nif (pick) return;',
 `hardErr = 0; slow = Math.max(1, slow / 2);
if (pick) return;
ST.ok++; ST.lat.push(now() - t1);
if (q && !(q.data && q.data.result)) { ST.nodata++; if (ST.nodata <= 3) P("noData" + at, [q.status, q.c_url || null, String(q.messages || "").slice(0, 60), now() - t0]);
if (q.status === false && typeof q.c_url === "string" && /^leftTicket\\/query[A-Za-z]*$/.test(q.c_url) && q.c_url !== QPATH) { P("cUrl", [QPATH, q.c_url]); QPATH = q.c_url; } }`],
['} catch (e) { if (!pick) P("queryErr", [++qerr, String(e)]); }', '} catch (e) { if (!pick) { if (e && e.name === "AbortError") ST.abort++; P("queryErr", [++qerr, String(e)]); } }'],
// 6 poll loop: longer window with a gentle tail, pause instead of giving up when blocked
['while (!pick && !blocked && now() < dl) { if (inflight < (slow > 1 ? 1 : C.MAX_INFLIGHT)) fire(); await sleepW((now() - tp > C.SLOW_AFTER_MS ? C.SLOW_STAGGER_MS : C.STAGGER_MS) * slow); }',
 `let blk = 0;
while (!pick && now() < dl) {
if (blocked) { if (++blk > 3) break; P("blockedPause" + at, [blk, now() - t0]); await sleep(C.BLOCK_PAUSE_MS); blocked = false; hardErr = 0; continue; }
const el = now() - tp, tail = el > C.POLL_TAIL_AFTER_MS;
if (inflight < (slow > 1 ? 1 : tail ? 2 : C.MAX_INFLIGHT)) fire();
await sleepW((tail ? C.POLL_TAIL_STAGGER_MS : el > C.SLOW_AFTER_MS ? C.SLOW_STAGGER_MS : C.STAGGER_MS) * slow);
}`],
['lap("pick" + at); P("pick" + at,', 'const sl2 = ST.lat.slice().sort((a, b) => a - b); P("pollStats" + at, { polls, ok: ST.ok, abort: ST.abort, http: ST.http, bad: ST.bad, nodata: ST.nodata, latMin: sl2[0], latMed: sl2[sl2.length >> 1], latMax: sl2[sl2.length - 1], tmo: C.POLL_TMO_MS });\nlap("pick" + at); P("pick" + at,'],
// 7 submitOrderRequest: retry in place on a transient busy reply (no order is created by this call)
['const sub = await ni("submitOrderRequest", "leftTicket/submitOrderRequest", {', 'const subF = hg => ni("submitOrderRequest", "leftTicket/submitOrderRequest", {'],
['undefined: "" }, true, C.HARD_MS, C.SUB_HEDGE_MS);',
 `undefined: "" }, true, C.HARD_MS, hg);
let sub = await subF(C.SUB_HEDGE_MS);
for (let sa = 0; sa < C.SUB_BUSY_RETRIES && sub.j && !sub.j.status && cls(JSON.stringify(sub.j.messages || "")) === 1; sa++) {
P("subRetry" + at + "_" + sa, [sub.j.messages, now() - t0]); await sleep(C.SUB_BUSY_MS); sub = await subF(0);
}`],
// 8 optional early pre-confirm baseline (default off)
['R = F.queryLeftTicketRequestDTO;\n', 'R = F.queryLeftTicketRequestDTO;\nif (!C.DRY && C.EARLY_C0 && !c0P) c0P = baseP.then(() => cst(""));\n'],
// 9 wait loop: look at orderId first; order/queue-state probe runs in the background
['let gotOrd = 0, cfail = null,', 'let cstP = null, cstRes = null, lastCst = now(), gotOrd = 0, cfail = null,'],
['if (i % 4 === 3) { const s2 = await cst(cm0);', 'if (C.CST_MS <= 0 && i % 4 === 3) { const s2 = await cst(cm0);'],
['if (wd.orderId) { gotId = wd.orderId; lap("orderId"); break; }\n',
 `if (wd.orderId) { gotId = wd.orderId; lap("orderId"); break; }
if (C.CST_MS > 0) {
if (cstRes) { const s2 = cstRes; cstRes = null; if (s2.k === "order") { gotOrd = 1; break; } if (s2.k === "fail") { cfail = s2.m; break; } }
if (!cstP && now() - lastCst >= C.CST_MS) { lastCst = now(); cstP = cst(cm0).then(r => { cstRes = r; cstP = null; }); }
}
`],
// 10 retry gate (order check) in parallel with the next poll
['const bad = []; let last = "";',
 `const bad = []; let last = "", gateP = null;
const gateOk = async () => { if (!gateP) return true; const ex = await gateP; gateP = null; if (ex !== false) { P("done", "after '" + last + "' " + ordTxt(ex) + ": CHECK 12306 My Orders; not retrying"); return false; } return true; };`],
['const pick = await findPick(bad, at);\nif (!pick) {', 'const pick = await findPick(bad, at);\nif (!(await gateOk())) break;\nif (!pick) {'],
['const ex = await newOrder(C.FINAL_CHK_MS); if (ex !== false) { P("done", "after \'" + last + "\' " + ordTxt(ex) + ": CHECK 12306 My Orders; not retrying"); break; }\nif (r.ex)',
 `if (C.PAR_GATE) gateP = newOrder(C.FINAL_CHK_MS); else { const ex = await newOrder(C.FINAL_CHK_MS); if (ex !== false) { P("done", "after '" + last + "' " + ordTxt(ex) + ": CHECK 12306 My Orders; not retrying"); break; } }
if (r.ex)`],
];
for (const l of legs) {
  let s = fs.readFileSync(IN + l + "_v12.js", "utf8");
  for (const [a, b] of patches) { const i = s.indexOf(a); if (i < 0 || s.indexOf(a, i + 1) >= 0) throw new Error(l + ": patch not unique/missing: " + a.slice(0, 50)); s = s.replace(a, () => b); }
  fs.writeFileSync(OUT + l + "_v13.js", s); console.log("wrote", l + "_v13.js");
}
