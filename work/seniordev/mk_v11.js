// Generator: builds leg_*_v11.js from v10 files by exact-string patches (each patch must match exactly once).
const fs = require("fs"), path = require("path");
const IN = "/home/claude/out/v10/", OUT = "/home/claude/out/seniordev/";
const legs = { "leg1_C86_v10.js": "leg_1_C86_v11.js", "leg2_C441_v10.js": "leg_2_C441_v11.js", "leg3_C88_v10.js": "leg_3_C88_v11.js", "leg4_C396_v10.js": "leg_4_C396_v11.js" };
const patches = [
// 1. config flags (all experimental flags default OFF)
['MODE: "nopp", HEDGE_MS: 1800,', 'MODE: "nopp", PAR_QC: 0, SUB_HEDGE_MS: 0, INIT_HEDGE_MS: 0, HEDGE_MS: 1800,'],
['P("mode", MODE);', 'P("mode", MODE + " v11 parQC=" + C.PAR_QC + " subHedge=" + C.SUB_HEDGE_MS + " initHedge=" + C.INIT_HEDGE_MS);'],
// 2. post(): abort timer may be re-armed instead of aborting while hold() says a token was already seen
['if (x.ms) { const ac = new AbortController(); sig = ac.signal; id = setTimeout(() => ac.abort(), x.ms); }',
 'if (x.ms) { const ac = new AbortController(); sig = ac.signal; const arm = ms => setTimeout(() => { if (x.hold && x.hold() && ms < C.INIT_MAX_MS) id = arm(C.INIT_MAX_MS - ms); else ac.abort(); }, ms); id = arm(x.ms); }'],
// 3. dual(): second copy of a request after hg ms, first parsed reply wins (used only for submitOrderRequest, opt-in)
['const ni = async (name, p, o, canRetry, hard = C.HARD_MS) => {',
 `const dual = (p, o, hg, ac, name) => new Promise(res => {
let n = 0, bad = 0, done = 0, h, last; const acs = [ac];
const end = (v, w) => { if (done) return; done = 1; clearTimeout(h); res(v); acs.forEach(a => { if (a !== w) a.abort(); }); };
const go = a => { n++; post(p, o, { sig: a.signal, tag: a === ac ? "" : "H" }).then(x => { if (x.j) end({ x }, a); else { last = { x }; if (++bad >= n) end(last, a); } }, e => { last = { e }; if (++bad >= n) end(last, a); }); };
ac.signal.addEventListener("abort", () => { done = 1; clearTimeout(h); acs.forEach(a => a.abort()); });
h = setTimeout(() => { if (done) return; const a2 = new AbortController(); acs.push(a2); P("hedge_" + name, now() - t0); go(a2); }, hg);
go(ac);
});
const ni = async (name, p, o, canRetry, hard = C.HARD_MS, hg = 0) => {`],
['const pr = post(p, o, { sig: ac.signal, tag: a ? "R" : "" }).then(x => ({ x }), e => ({ e }));',
 'const pr = hg && !a ? dual(p, o, hg, ac, name) : post(p, o, { sig: ac.signal, tag: a ? "R" : "" }).then(x => ({ x }), e => ({ e }));'],
// 4. submitOrderRequest gets the hedge parameter
['query_to_station_name: C.TO[1], undefined: "" }, true);', 'query_to_station_name: C.TO[1], undefined: "" }, true, C.HARD_MS, C.SUB_HEDGE_MS);'],
// 5. initDc: first attempt may time out early (INIT_HEDGE_MS) only while no token has been seen
['{ tok: launch, ms: C.INIT_MAX_MS, tag: a ? "R" : "" }', '{ tok: launch, ms: a || !C.INIT_HEDGE_MS ? C.INIT_MAX_MS : C.INIT_HEDGE_MS, hold: () => !!started, tag: a ? "R" : "" }'],
// 6. book(): extra state, qcCall, c0P (pre-confirm order-cache baseline moved off the critical path)
['let chkP = null, token, F, R, use, d, okc = false, lost = true;', 'let chkP = null, token, F, R, use, d, okc = false, lost = true, c0P = null, cntP = null;'],
['let init = null;\nfor (let a = 0; a < 2 && !init; a++)', `const qcCall = () => hedge(CP + "getQueueCount", { train_date: gmtDate, train_no: R.train_no, stationTrainCode: R.station_train_code, seatType: sc,
fromStationTelecode: R.from_station_telecode || R.from_station, toStationTelecode: R.to_station_telecode || R.to_station, leftTicket: R.ypInfoDetail,
purpose_codes: "00", train_location: F.train_location, _json_att: "", REPEAT_SUBMIT_TOKEN: token }, "qc", r => !!r.j, C.QC_MAX_MS);
let init = null;
for (let a = 0; a < 2 && !init; a++)`],
['R = F.queryLeftTicketRequestDTO;\n', 'R = F.queryLeftTicketRequestDTO;\nif (C.PAR_QC && chkP) { cntP = qcCall(); P("parQC", now() - t0); if (!C.DRY) c0P = baseP.then(() => cst("")); }\n'],
[/const cnt = await hedge\(CP \+ "getQueueCount"[\s\S]*?C\.QC_MAX_MS\);\n/.source,
 'if (!C.DRY && !c0P) c0P = baseP.then(() => cst(""));\nconst cnt = await (cntP || qcCall());\n', true],
['const c0 = await cst(""); const cm0', 'const c0 = c0P ? await c0P : await cst(""); lap("preConfirm" + at); const cm0'],
];
for (const [src, dst] of Object.entries(legs)) {
  let s = fs.readFileSync(IN + src, "utf8");
  for (const [a, b, isRe] of patches) {
    if (isRe) { const re = new RegExp(a); if (!re.test(s)) throw new Error(src + ": regex patch missed"); s = s.replace(re, () => b); }
    else { const i = s.indexOf(a); if (i < 0 || s.indexOf(a, i + 1) >= 0) throw new Error(src + ": patch not unique/missing: " + a.slice(0, 50)); s = s.replace(a, () => b); }
  }
  fs.writeFileSync(OUT + dst, s); console.log("wrote", dst);
}
