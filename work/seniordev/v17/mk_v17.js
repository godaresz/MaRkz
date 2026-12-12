// Generator: builds leg_*_v17.js from v16 (= v15 + v16 patches). Exact-string patches; each must match exactly once. TASK blocks untouched.
const fs = require("fs");
const IN = "/home/claude/out/seniordev/v16/", OUT = "/home/claude/out/seniordev/v17/";
const legs = ["leg_1_C86", "leg_2_C441", "leg_3_C88", "leg_4_C396"];
const patches = [
['" v16 parQC="', '" v17 parQC="'],
// A. getQueueCount (read-only query, creates no order) runs in parallel with checkOrderInfo. PAR_QC was 0.
//    Safety net: if that early (parallel) call is refused for ANY reason, ask again once after checkOrderInfo returned (serialised) instead of restarting the attempt.
['PAR_QC: 0,', 'PAR_QC: 1, HARD_PRE_MS: 6000,'],
['let cnt = await (cntP || qcCall());', 'const parQ = !!cntP; let cnt = await (cntP || qcCall());'],
['cnt.j && !cnt.j.status && cls(JSON.stringify(cnt.j.messages || "")) === 1)); qa++) {', 'cnt.j && !cnt.j.status && (cls(JSON.stringify(cnt.j.messages || "")) === 1 || (parQ && !qa)))); qa++) {'],
// B. order-cache snapshot (read-only) starts at pick time, so confirm never waits for it
['let chkP = null, token, F, R, use, d, okc = false, lost = true, c0P = null, cntP = null;', 'let chkP = null, token, F, R, use, d, okc = false, lost = true, c0P = null, cntP = null;\nif (!C.DRY) c0P = baseP.then(() => cst(""));'],
// C. pre-confirm stalls: shorter hard timeout for submitOrderRequest / checkOrderInfo (existing single restart; no order can exist before confirm), initDc first-byte 7000 -> 5500
['true, C.HARD_MS, hg);', 'true, C.HARD_PRE_MS, hg);'],
['REPEAT_SUBMIT_TOKEN: tok }, true);', 'REPEAT_SUBMIT_TOKEN: tok }, true, C.HARD_PRE_MS);'],
['INIT_FIRST_MS: 7000,', 'INIT_FIRST_MS: 5500,'],
// D. hidden-tab: timers via a Web Worker (not throttled like page timers). Used only after the worker answered a ping; falls back to setTimeout if no worker / CSP block / no reply.
['const sleep = ms => new Promise(r => setTimeout(r, ms));',
`const WK = (() => { const o = { ok: false, dead: 0, n: 0, cb: {}, w: null };
try { if (typeof Worker === "undefined") return o; const w = new Worker(URL.createObjectURL(new Blob(["onmessage=function(e){var d=e.data;setTimeout(function(){postMessage(d.i)},d.ms)}"], { type: "text/javascript" })));
w.onmessage = e => { if (e.data === 0) { o.ok = true; return; } const f = o.cb[e.data]; if (f) f(); }; w.onerror = () => { o.ok = false; o.dead = 1; }; o.w = w; w.postMessage({ i: 0, ms: 0 }); } catch (e) {} return o; })();
const tick = (ms, cx) => new Promise(r => {
if (!WK.ok || WK.dead || ms < 1) { const id = setTimeout(r, ms); if (cx) cx.f = () => { clearTimeout(id); r(); }; return; }
const i = ++WK.n; let done = 0, fb; const fin = () => { if (done) return; done = 1; delete WK.cb[i]; clearTimeout(fb); r(); };
fb = setTimeout(() => { if (!done) { WK.dead = 1; fin(); } }, ms + 1500); WK.cb[i] = fin; if (cx) cx.f = fin; WK.w.postMessage({ i, ms });
});
const sleep = ms => tick(ms);`],
['const sleepW = ms => new Promise(r => { const id = setTimeout(r, ms); wake = () => { clearTimeout(id); r(); }; });', 'const sleepW = ms => { const cx = {}; wake = () => { if (cx.f) cx.f(); }; return tick(ms, cx); };'],
['clearInterval(lagId); P("lagMaxMs", lagMax);', 'clearInterval(lagId); P("lagMaxMs", lagMax); P("worker", [WK.ok, !!WK.dead]); try { if (WK.w) WK.w.terminate(); } catch (e) {}'],
// E. logging only: largest "Age" header seen on queryG (shows if an edge cache serves stale answers at release)
['let offLo = -Infinity, offHi = Infinity, offMs = 0, samples = 0;', 'let offLo = -Infinity, offHi = Infinity, offMs = 0, samples = 0, ageMax = 0;'],
['* 1000, mid = (t1 + t2) / 2,', '* 1000; ageMax = Math.max(ageMax, age); const mid = (t1 + t2) / 2,'],
['tmo: C.POLL_TMO_MS });', 'tmo: C.POLL_TMO_MS, ageMaxMs: ageMax });'],
];
for (const l of legs) {
  let s = fs.readFileSync(IN + l + "_v16.js", "utf8");
  for (const [a, b] of patches) { const i = s.indexOf(a); if (i < 0 || s.indexOf(a, i + 1) >= 0) throw new Error(l + ": patch not unique/missing: " + a.slice(0, 60)); s = s.replace(a, () => b); }
  fs.writeFileSync(OUT + l + "_v17.js", s); console.log("wrote", l + "_v17.js");
}
