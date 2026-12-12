// v18 = v15 + only safe pieces: Worker timer, c0 snapshot at pick, Age/vis logging. No PAR_QC, no check retry, no shorter timeouts.
const fs = require("fs");
const IN = "/home/claude/out/seniordev/v15/", OUT = "/home/claude/out/seniordev/v18/";
const legs = ["leg_1_C86", "leg_2_C441", "leg_3_C88", "leg_4_C396"];
const patches = [
 [
  "\" v15 parQC=\"",
  "\" v18 parQC=\""
 ],
 [
  "let chkP = null, token, F, R, use, d, okc = false, lost = true, c0P = null, cntP = null;",
  "let chkP = null, token, F, R, use, d, okc = false, lost = true, c0P = null, cntP = null;\nif (!C.DRY) c0P = baseP.then(() => cst(\"\"));"
 ],
 [
  "const sleep = ms => new Promise(r => setTimeout(r, ms));",
  "const WK = (() => { const o = { ok: false, dead: 0, n: 0, cb: {}, w: null };\ntry { if (typeof Worker === \"undefined\") return o; const w = new Worker(URL.createObjectURL(new Blob([\"onmessage=function(e){var d=e.data;setTimeout(function(){postMessage(d.i)},d.ms)}\"], { type: \"text/javascript\" })));\nw.onmessage = e => { if (e.data === 0) { o.ok = true; return; } const f = o.cb[e.data]; if (f) f(); }; w.onerror = () => { o.ok = false; o.dead = 1; }; o.w = w; w.postMessage({ i: 0, ms: 0 }); } catch (e) {} return o; })();\nconst tick = (ms, cx) => new Promise(r => {\nif (!WK.ok || WK.dead || ms < 1) { const id = setTimeout(r, ms); if (cx) cx.f = () => { clearTimeout(id); r(); }; return; }\nconst i = ++WK.n; let done = 0, fb; const fin = () => { if (done) return; done = 1; delete WK.cb[i]; clearTimeout(fb); r(); };\nfb = setTimeout(() => { if (!done) { WK.dead = 1; fin(); } }, ms + 1500); WK.cb[i] = fin; if (cx) cx.f = fin; WK.w.postMessage({ i, ms });\n});\nconst sleep = ms => tick(ms);"
 ],
 [
  "const sleepW = ms => new Promise(r => { const id = setTimeout(r, ms); wake = () => { clearTimeout(id); r(); }; });",
  "const sleepW = ms => { const cx = {}; wake = () => { if (cx.f) cx.f(); }; return tick(ms, cx); };"
 ],
 [
  "clearInterval(lagId); P(\"lagMaxMs\", lagMax);",
  "clearInterval(lagId); P(\"lagMaxMs\", lagMax); P(\"worker\", [WK.ok, !!WK.dead]); try { if (WK.w) WK.w.terminate(); } catch (e) {}"
 ],
 [
  "let offLo = -Infinity, offHi = Infinity, offMs = 0, samples = 0;",
  "let offLo = -Infinity, offHi = Infinity, offMs = 0, samples = 0, ageMax = 0;"
 ],
 [
  "* 1000, mid = (t1 + t2) / 2,",
  "* 1000; ageMax = Math.max(ageMax, age); const mid = (t1 + t2) / 2,"
 ],
 [
  "tmo: C.POLL_TMO_MS });",
  "tmo: C.POLL_TMO_MS, ageMaxMs: ageMax });"
 ],
 [
  "const tp = now(), dl = tp + C.POLL_MAX_MS;",
  "const vis = () => { try { return [document.visibilityState, document.hasFocus()]; } catch (e) { return \"n/a\"; } }; P(\"vis\" + at, vis()); if (vis()[0] === \"hidden\") P(\"WARN\", \"tab hidden: timers throttled, bring tab to front\");\nconst tp = now(), dl = tp + C.POLL_MAX_MS;"
 ]
];
for (const l of legs) {
  let s = fs.readFileSync(IN + l + "_v15.js", "utf8");
  for (const [a, b] of patches) { const i = s.indexOf(a); if (i < 0 || s.indexOf(a, i + 1) >= 0) throw new Error(l + ": patch not unique/missing: " + a.slice(0, 60)); s = s.replace(a, () => b); }
  fs.writeFileSync(OUT + l + "_v18.js", s); console.log("wrote", l + "_v18.js");
}
