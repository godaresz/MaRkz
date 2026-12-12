// Generator: builds leg_*_v15.js from v14 (exact-string patches; each must match exactly once).
const fs = require("fs");
const IN = "/home/claude/out/seniordev/v14/", OUT = "/home/claude/out/seniordev/v15/";
const legs = ["leg_1_C86", "leg_2_C441", "leg_3_C88", "leg_4_C396"];
const patches = [
['" v14 parQC="', '" v15 parQC="'],
// 1. longer ticket search window (7 Dec real day: ticket seen at +25/+27s)
['POLL_MAX_MS: 60000,', 'POLL_MAX_MS: 90000,'],
// 2. blocked (403/429) backoff: 5 progressive pauses instead of 3 fixed
['BLOCK_PAUSE_MS: 3000,', 'BLOCK_PAUSE_MS: 3000, BLOCK_MAX: 5, BASE_LATE_TRIES: 6, BASE_LATE_MS: 700,'],
['if (++blk > 3) break; P("blockedPause" + at, [blk, now() - t0]); await sleep(C.BLOCK_PAUSE_MS);', 'if (++blk > C.BLOCK_MAX) break; P("blockedPause" + at, [blk, now() - t0]); await sleep(C.BLOCK_PAUSE_MS * blk);'],
// 3. initDc: restart earlier when no token/response by INIT_FIRST_MS; once the token streamed, allow up to INIT_MAX_MS (single extension, no loop)
['INIT_MAX_MS: 12000,', 'INIT_MAX_MS: 12000, INIT_FIRST_MS: 7000,'],
['if (x.ms) { const ac = new AbortController(); sig = ac.signal; const arm = ms => setTimeout(() => { if (x.hold && x.hold() && ms < C.INIT_MAX_MS) id = arm(C.INIT_MAX_MS - ms); else ac.abort(); }, ms); id = arm(x.ms); }',
 'if (x.ms) { const ac = new AbortController(); let ext = 0; sig = ac.signal; const arm = ms => setTimeout(() => { if (x.hold && x.hold() && !ext++ && ms < C.INIT_MAX_MS) id = arm(C.INIT_MAX_MS - ms); else ac.abort(); }, ms); id = arm(x.ms); }'],
['{ tok: launch, ms: C.INIT_MAX_MS, hold:', '{ tok: launch, ms: C.INIT_FIRST_MS, hold:'],
// 4. pre-confirm stalls (submit/check/qc/initDc create no order): skip the order probe on hard timeout, restart at once
['const ex = await newOrder(C.FINAL_CHK_MS); if (ex !== false) throw oErr(name, ex);\nif (!canRetry', 'const ex = confSent || name === "confirmSingleForQueue" ? await newOrder(C.FINAL_CHK_MS) : false; if (ex !== false) throw oErr(name, ex);\nif (!canRetry'],
// 5. getQueueCount refused with token/session-type or empty message: retry same candidate, do not exclude
['if (!cnt.j.status) return bail("getQueueCount refused", cnt.j.messages || "");', '{ if (!cnt.j.status) { const qm = cnt.j.messages || ""; return bail("getQueueCount refused", qm, undefined, !qm.length || /token|重复提交|重新|登录/i.test(JSON.stringify(qm))); } }'],
// 6. baseline 'unknown': keep trying to learn it (only while no confirm sent; discard late answers after confirm)
['P("baselineOrders", "unknown");\n})();', `P("baselineOrders", "unknown");
})();
const lateP = baseP.then(async () => { for (let i = 0; i < C.BASE_LATE_TRIES && base === null && !confSent; i++) { await sleep(C.BASE_LATE_MS); if (base !== null || confSent) return; const l = await probe(C.ORDER_CHK_MS); if (l && base === null && !confSent) { base = l; P("baselineOrders", l); P("baselineLate", i + 1); if (l.length) P("WARN", "unfinished order exists"); return; } } }).catch(() => {});
`],
// newOrder (duplicate guard) waits for the late baseline while no confirm has been sent
['const newOrder = async ms => { await baseP; const l', 'const newOrder = async ms => { await baseP; if (base === null && !confSent) await lateP; const l'],
];
for (const l of legs) {
  let s = fs.readFileSync(IN + l + "_v14.js", "utf8");
  for (const [a, b] of patches) { const i = s.indexOf(a); if (i < 0 || s.indexOf(a, i + 1) >= 0) throw new Error(l + ": patch not unique/missing: " + a.slice(0, 60)); s = s.replace(a, () => b); }
  fs.writeFileSync(OUT + l + "_v15.js", s); console.log("wrote", l + "_v15.js");
}
