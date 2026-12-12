// Generator: builds leg_*_vB.js from v15 (exact-once string patches). Output only under team/B/.
const fs = require("fs");
const IN = "/home/claude/out/seniordev/v15/", OUT = "/home/claude/out/seniordev/team/B/";
const legs = ["leg_1_C86", "leg_2_C441", "leg_3_C88", "leg_4_C396"];
const patches = [
['" v15 parQC="', '" vB parQC="'],
// 1. tail mode later and denser: ticket was seen at +25/+27s on 7 Dec; keep fast polling until 45s, then 2 inflight / 500ms
['POLL_TAIL_AFTER_MS: 25000, POLL_TAIL_STAGGER_MS: 1000,', 'POLL_TAIL_AFTER_MS: 45000, POLL_TAIL_STAGGER_MS: 500, PRE_MS: 20000, PRE_STEP_MS: 1300,'],
// 2. low-rate pre-poll (1 per ~1.3s) from 20s before release: more clock samples at different phases, catches an early publish
['let warmN = 0;', 'let warmN = 0, preAt = 0;'],
['} else await sleep(Math.max(10, Math.min(250, left - C.WARM_MS)));', '} else { if (left < C.PRE_MS && now() - preAt > C.PRE_STEP_MS) { preAt = now(); fire(); } await sleep(Math.max(10, Math.min(250, left - C.WARM_MS))); }'],
// 3. log the winning response: latency, Date and Age headers (real-day evidence of publish vs. detect lag)
['if (f) { pick = f; pickAt = rel ? srvNow() - rel : 0; for (const a of live) a.abort(); wake(); }', 'if (f) { pick = f; pickAt = rel ? srvNow() - rel : 0; try { P("pickHdr" + at, [now() - t1, resp.headers.get("date"), resp.headers.get("age"), Math.round(offMs), offHi - offLo]); } catch (e) {} for (const a of live) a.abort(); wake(); }'],
];
for (const l of legs) {
  let s = fs.readFileSync(IN + l + "_v15.js", "utf8");
  for (const [a, b] of patches) { const i = s.indexOf(a); if (i < 0 || s.indexOf(a, i + 1) >= 0) throw new Error(l + ": patch not unique/missing: " + a.slice(0, 60)); s = s.replace(a, () => b); }
  fs.writeFileSync(OUT + l + "_vB.js", s); console.log("wrote", l + "_vB.js");
}
