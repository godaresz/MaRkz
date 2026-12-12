// Generator: builds leg_*_v16.js from v15 (exact-string patches; each must match exactly once). TASK blocks untouched.
const fs = require("fs");
const IN = "/home/claude/out/seniordev/v15/", OUT = "/home/claude/out/seniordev/v16/";
const legs = ["leg_1_C86", "leg_2_C441", "leg_3_C88", "leg_4_C396"];
const patches = [
['" v15 parQC="', '" v16 parQC="'],
// 1. checkOrderInfo busy: retry on same token inside the attempt (no order is created before confirm)
['POLL_TAIL_AFTER_MS: 25000, POLL_TAIL_STAGGER_MS: 1000,', 'POLL_TAIL_AFTER_MS: 45000, POLL_TAIL_STAGGER_MS: 500, CHK_BUSY_RETRIES: 2, CHK_BUSY_MS: 400,'],
['d = (chk.j && chk.j.data) || {};\nP("checkOrderInfo" + at,',
 'd = (chk.j && chk.j.data) || {};\nfor (let ca = 0; ca < C.CHK_BUSY_RETRIES && !d.submitStatus && chk.j && cls(JSON.stringify(d.errMsg || chk.j.messages || "")) === 1; ca++) { P("chkRetry" + at + "_" + ca, [d.errMsg || chk.j.messages, now() - t0]); await sleep(C.CHK_BUSY_MS); chk = await chkOf(use, token); d = (chk.j && chk.j.data) || {}; }\nP("checkOrderInfo" + at,'],
// 3. log tab visibility/focus before polling (hidden tab => throttled timers)
['const tp = now(), dl = tp + C.POLL_MAX_MS;', 'const vis = () => { try { return [document.visibilityState, document.hasFocus()]; } catch (e) { return "n/a"; } }; P("vis" + at, vis()); if (vis()[0] === "hidden") P("WARN", "tab hidden: timers throttled, bring tab to front");\nconst tp = now(), dl = tp + C.POLL_MAX_MS;'],
];
for (const l of legs) {
  let s = fs.readFileSync(IN + l + "_v15.js", "utf8");
  for (const [a, b] of patches) { const i = s.indexOf(a); if (i < 0 || s.indexOf(a, i + 1) >= 0) throw new Error(l + ": patch not unique/missing: " + a.slice(0, 60)); s = s.replace(a, () => b); }
  fs.writeFileSync(OUT + l + "_v16.js", s); console.log("wrote", l + "_v16.js");
}
