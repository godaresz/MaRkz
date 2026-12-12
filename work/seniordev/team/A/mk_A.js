// Generator: builds leg_*_vA.js from v15 (exact-once string patches). TASK blocks untouched.
// A1 pre-release baseline cst("") (read-only query) so it is not on the critical path after checkOrderInfo.
// A2 QC_BUSY_MS 400->200 (getQueueCount busy retry, read-only).
// A3 resource-timing diagnostics (protocol, connect, TTFB per chain call) + bigger timing buffer. No network effect.
const fs = require("fs");
const IN = "/home/claude/out/seniordev/v15/", OUT = "/home/claude/out/seniordev/team/A/";
const legs = ["leg_1_C86", "leg_2_C441", "leg_3_C88", "leg_4_C396"];
const patches = [
['" v15 parQC="', '" vA parQC="'],
['QC_BUSY_RETRIES: 2, QC_BUSY_MS: 400,', 'QC_BUSY_RETRIES: 2, QC_BUSY_MS: 200,'],
['window.__running = true;\n', 'window.__running = true;\ntry { performance.setResourceTimingBufferSize(3000); } catch (e) {}\n'],
['let cache = null, cacheAt = 0, tryAt = 0, ppBusy = null;', 'let cache = null, cacheAt = 0, tryAt = 0, ppBusy = null, c0Pre = null;'],
['if (!ppBusy && left > 8000 && now() - tryAt >', 'if (!C.DRY && !c0Pre && left < 12000) { c0Pre = baseP.then(() => cst("")); P("c0Pre", now() - t0); }\nif (!ppBusy && left > 8000 && now() - tryAt >'],
['if (!C.DRY && !c0P) c0P = baseP.then(() => cst(""));\nlet cnt', 'if (!C.DRY && !c0P) c0P = at === 0 && c0Pre ? c0Pre.then(r => r || cst("")) : baseP.then(() => cst(""));\nlet cnt'],
['P("spikes", sp);', `P("spikes", sp);
try { const rx = /otn\\/(leftTicket\\/submitOrderRequest|confirmPassenger\\/(initDc|checkOrderInfo|getQueueCount|getPassengerDTOs|confirmSingleForQueue|queryOrderWaitTime)|leftTicket\\/queryG)/, to = performance.timeOrigin, es = performance.getEntriesByType("resource").filter(e => rx.test(e.name));
P("netProto", [es.length, es.length ? es[es.length - 1].nextHopProtocol : null]);
P("netChain", es.filter(e => !/queryG/.test(e.name)).slice(0, 40).map(e => [e.name.split("?")[0].split("/").pop(), Math.round(e.startTime + to - t0), Math.round(e.connectEnd - e.connectStart), Math.round(e.requestStart - e.startTime), Math.round(e.responseStart - e.requestStart), Math.round(e.responseEnd - e.responseStart), e.nextHopProtocol].join(" "))); } catch (e) {}`],
];
for (const l of legs) {
  let s = fs.readFileSync(IN + l + "_v15.js", "utf8");
  for (const [a, b] of patches) { const i = s.indexOf(a); if (i < 0 || s.indexOf(a, i + 1) >= 0) throw new Error(l + ": patch not unique/missing: " + a.slice(0, 60)); s = s.replace(a, () => b); }
  fs.writeFileSync(OUT + l + "_vA.js", s); console.log("wrote", l + "_vA.js");
}
