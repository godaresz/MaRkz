const fs = require("fs");
const IN = "/home/claude/out/seniordev/v15/", OUT = "/home/claude/out/seniordev/team/AB/";
const legs = ["leg_1_C86", "leg_2_C441", "leg_3_C88", "leg_4_C396"];
const patches = [
['" v15 parQC="', '" vAB parQC="'],
// 1. tail mode later and denser: ticket was seen at +25/+27s on 7 Dec; keep fast polling until 45s, then 2 inflight / 500ms
['POLL_TAIL_AFTER_MS: 25000, POLL_TAIL_STAGGER_MS: 1000,', 'POLL_TAIL_AFTER_MS: 45000, POLL_TAIL_STAGGER_MS: 500, PRE_MS: 20000, PRE_STEP_MS: 1300,'],
// 2. low-rate pre-poll (1 per ~1.3s) from 20s before release: more clock samples at different phases, catches an early publish
['let warmN = 0;', 'let warmN = 0, preAt = 0;'],
['} else await sleep(Math.max(10, Math.min(250, left - C.WARM_MS)));', '} else { if (left < C.PRE_MS && now() - preAt > C.PRE_STEP_MS) { preAt = now(); fire(); } await sleep(Math.max(10, Math.min(250, left - C.WARM_MS))); }'],
// 3. log the winning response: latency, Date and Age headers (real-day evidence of publish vs. detect lag)
['if (f) { pick = f; pickAt = rel ? srvNow() - rel : 0; for (const a of live) a.abort(); wake(); }', 'if (f) { pick = f; pickAt = rel ? srvNow() - rel : 0; try { P("pickHdr" + at, [now() - t1, resp.headers.get("date"), resp.headers.get("age"), Math.round(offMs), offHi - offLo]); } catch (e) {} for (const a of live) a.abort(); wake(); }'],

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
  fs.writeFileSync(OUT + l + "_vAB.js", s); console.log("wrote", l + "_vAB.js");
}
