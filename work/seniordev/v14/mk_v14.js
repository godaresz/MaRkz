// Generator: builds leg_*_v14.js from v13 (exact-string patches; each must match exactly once).
const fs = require("fs");
const IN = "/home/claude/out/seniordev/v13/", OUT = "/home/claude/out/seniordev/v14/";
const legs = ["leg_1_C86", "leg_2_C441", "leg_3_C88", "leg_4_C396"];
const patches = [
['POLL_TMO_MS: 3000,', 'POLL_TMO_MS: 6000,'],
['ATTEMPTS: 4,', 'ATTEMPTS: 5, SAME_RETRIES: 2,'],
['" v13 parQC="', '" v14 parQC="'],
// event-loop lag monitor (diagnoses timers that fire late / polls=1 with no abort)
['const H = { "Content-Type"', 'let lagMax = 0, lagAt = now(); const lagId = setInterval(() => { const n = now(); lagMax = Math.max(lagMax, n - lagAt - 250); lagAt = n; }, 250);\nconst H = { "Content-Type"'],
['P("spikes", sp); window.__running = false;', 'P("spikes", sp); clearInterval(lagId); P("lagMaxMs", lagMax); window.__running = false;'],
// grab: value must start with "{" (e.g. "=null" must not match a later brace)
['const j = src.indexOf("{", m.index + m[0].length - 1); let d = 0, q = null, esc = false;',
 'let j = m.index + m[0].length; while (j < src.length && /\\s/.test(src[j])) j++; if (src[j] !== "{") return null; let d = 0, q = null, esc = false;'],
// bail: optional "same" = retry the SAME candidate (not excluded) from submitOrderRequest
['const bail = (why, m, k) => { m = typeof m === "string" ? m : JSON.stringify(m || ""); k = k === undefined ? cls(m) : k; P("fail" + at, why + " " + m); return { retry: k < 2, ex: k ? null : key, why: why + " " + m }; };',
 'const bail = (why, m, k, same) => { m = typeof m === "string" ? m : JSON.stringify(m || ""); k = k === undefined ? cls(m) : k; P("fail" + at, why + " " + m); return { retry: k < 2, ex: k || same ? null : key, same: same && k < 2 ? key : null, why: why + " " + m }; };'],
['return bail("submitOrderRequest refused", sub.j ? sub.j.messages : sub.t.slice(0, 80));', 'return bail("submitOrderRequest refused", sub.j ? sub.j.messages : sub.t.slice(0, 80), undefined, !sub.j);'],
['return bail("checkOrderInfo refused (sold out?)", d.errMsg || (chk.j && chk.j.messages) || (chk.j ? "" : chk.t.slice(0, 80)));',
 '{ const cm1 = d.errMsg || (chk.j && chk.j.messages) || (chk.j ? "" : chk.t.slice(0, 80)); return bail("checkOrderInfo refused (sold out?)", cm1, undefined, !chk.j || !cm1 || /token|重复提交|重新|登录/i.test(JSON.stringify(cm1))); }'],
// initDc: single send; no/unusable page => restart whole book() from submitOrderRequest on the same candidate
['let init = null;\nfor (let a = 0; a < 2 && !init; a++) { try { init = await post(CP + "initDc", { _json_att: "" }, { tok: launch, ms: a || !C.INIT_HEDGE_MS ? C.INIT_MAX_MS : C.INIT_HEDGE_MS, hold: () => !!started, tag: a ? "R" : "" }); } catch (e) { P("initErr" + a, String(e)); if (started) break; } }\n',
 'let init = null, initE = "";\ntry { init = await post(CP + "initDc", { _json_att: "" }, { tok: launch, ms: C.INIT_MAX_MS, hold: () => !!started, tag: "" }); } catch (e) { initE = String(e); P("initErr" + at, initE); }\n'],
['token = started;\ntry { F = (new Function("return " + grab(init.t, "ticketInfoForPassengerForm")))(); } catch (e) { P("parseErr", String(e)); }\nif (!F || !token) { if (chkP) await settle(chkP); return bail("initDc page unusable (logged out?)", ""); }',
 `token = started;
if (!init) { if (chkP) await settle(chkP); return bail("initDc no response", initE, 1, true); }
try { F = (new Function("return " + grab(init.t, "ticketInfoForPassengerForm")))(); } catch (e) { P("parseErr" + at, String(e)); }
if (!(F && F.queryLeftTicketRequestDTO && F.leftTicketStr && F.key_check_isChange !== undefined) || !token) {
const tt = init.t || ""; P("initDiag" + at, { st: init.status, len: tt.length, tok: !!token, hasF: tt.indexOf("ticketInfoForPassengerForm") >= 0, fNull: /ticketInfoForPassengerForm\\s*=\\s*null/.test(tt), title: ((/<title>([^<]{0,60})/.exec(tt) || [])[1] || "") });
if (chkP) await settle(chkP); return bail("initDc page unusable (logged out?)", "", 1, true); }`],
// main loop: same-candidate retries are bounded by SAME_RETRIES, then the candidate is excluded
['const bad = []; let last = "", gateP = null;', 'const bad = [], sameN = {}; let last = "", gateP = null;'],
['if (r.ex) bad.push(r.ex); P("retrying", [at + 1, bad]);', 'if (r.same) { sameN[r.same] = (sameN[r.same] || 0) + 1; if (sameN[r.same] > C.SAME_RETRIES) bad.push(r.same); } else if (r.ex) bad.push(r.ex);\nP("retrying", [at + 1, bad, sameN]);'],
];
for (const l of legs) {
  let s = fs.readFileSync(IN + l + "_v13.js", "utf8");
  for (const [a, b] of patches) { const i = s.indexOf(a); if (i < 0 || s.indexOf(a, i + 1) >= 0) throw new Error(l + ": patch not unique/missing: " + a.slice(0, 60)); s = s.replace(a, () => b); }
  fs.writeFileSync(OUT + l + "_v14.js", s); console.log("wrote", l + "_v14.js");
}
