// Generator: builds leg_*_v12.js from the v11 files (exact-string patches, each must match once).
const fs = require("fs");
const IN = "/home/claude/out/seniordev/", OUT = "/home/claude/out/seniordev/v12/";
const legs = ["leg_1_C86", "leg_2_C441", "leg_3_C88", "leg_4_C396"];
const patches = [
['PAR_QC: 0, SUB_HEDGE_MS: 0, INIT_HEDGE_MS: 0,', 'PAR_QC: 0, SUB_HEDGE_MS: 0, INIT_HEDGE_MS: 0, QC_BUSY_RETRIES: 2, QC_BUSY_MS: 400,'],
['" v11 parQC="', '" v12 parQC="'],
['" initHedge=" + C.INIT_HEDGE_MS);', '" initHedge=" + C.INIT_HEDGE_MS + " qcBusyRetries=" + C.QC_BUSY_RETRIES);'],
['const cnt = await (cntP || qcCall());\n',
`let cnt = await (cntP || qcCall());
// getQueueCount is a read-only query (creates no order): on a transient busy reply or no reply, wait and ask again on the same token.
// With PAR_QC the first call may have raced checkOrderInfo; this retry runs after checkOrderInfo has returned (serialised).
for (let qa = 0; qa < C.QC_BUSY_RETRIES && (!cnt || (cnt.j && !cnt.j.status && cls(JSON.stringify(cnt.j.messages || "")) === 1)); qa++) {
P("qcRetry" + at + "_" + qa, [cnt ? cnt.j.messages : "no reply", now() - t0]); await sleep(C.QC_BUSY_MS); cnt = await qcCall();
}
`],
];
for (const l of legs) {
  let s = fs.readFileSync(IN + l + "_v11.js", "utf8");
  for (const [a, b] of patches) { const i = s.indexOf(a); if (i < 0 || s.indexOf(a, i + 1) >= 0) throw new Error(l + ": patch not unique/missing: " + a.slice(0, 40)); s = s.replace(a, () => b); }
  fs.writeFileSync(OUT + l + "_v12.js", s); console.log("wrote", l + "_v12.js");
}
