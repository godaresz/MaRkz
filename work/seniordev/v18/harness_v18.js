const fs = require("fs");
// Worker mock: WORKER=ok (default: real-like), dead (never replies), none (no Worker global)
if (process.env.WORKER !== "none") globalThis.Worker = class { constructor() { this.n = 0; globalThis.__wkN = 0; } postMessage(m) { globalThis.__wkN++; if (process.env.WORKER === "dead") return; setTimeout(() => this.onmessage && this.onmessage({ data: m.i }), m.ms); } terminate() {} };

const file = process.argv[2];
let code = fs.readFileSync(file, "utf8").replace(/RELEASE_Z: "[^"]+"/, 'RELEASE_Z: "2020-01-01T00:00:00Z"').replace("DRY: false","DRY: " + (process.env.DRY||"false") + (process.env.FLAGS?", "+process.env.FLAGS:"")).replace(/WAIT_MAX_MS: \d+/, "WAIT_MAX_MS: " + (process.env.WM || 20000));
const store = {}; globalThis.sessionStorage = { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
globalThis.window = globalThis;
const mode = process.argv[3] || "failthenok"; // failthenok | okfirst
let confirms = 0, orders = [], cacheFail = null, qlog = [];
const train = (code.match(/TRAINS: \["([^"]+)"/) || [])[1], from = (code.match(/FROM: \["(\w+)"/) || [])[1], to = (code.match(/TO: \["(\w+)"/) || [])[1];
const row = () => { const a = new Array(40).fill(""); a[0] = "SECRET%2B"; a[3] = train; a[6] = from; a[7] = to; a[11] = "Y"; a[30] = "5"; a[31] = "3"; return a.join("|"); };
const J = o => new Response(JSON.stringify(o), { status: 200 });
let waitN = 0, cT = 0, qcN = 0, chkInflight = 0, qgN = 0;
const LAT = +(process.env.LAT || 0), T0 = Date.now(); let subN = 0, initN = 0; const calls = [];
const sl = (ms, sig) => new Promise((res, rej) => { const id = setTimeout(res, ms); if (sig) sig.addEventListener("abort", () => { clearTimeout(id); rej(Object.assign(new Error("aborted"), { name: "AbortError" })); }); });
const realFetch = async (url, o = {}) => {
  const u = String(url), body = o.body || "";
  qlog.push(u.split("/").pop().split("?")[0]); const chkAtArrival = chkInflight;
  if (u.includes("submitOrderRequest")) { subN++; if (process.env.SLOWSUB && subN === 1) await sl(8000, o.signal); }
  if (u.includes("initDc")) { initN++; if (process.env.SLOWINIT && initN === 1) await sl(8000, o.signal); }
  if (u.includes("initDc") && process.env.INITMODE === "tokhang" && initN === 1) { const sg = o.signal; return new Response(new ReadableStream({ start(c) { c.enqueue(new TextEncoder().encode("var globalRepeatSubmitToken = 'TOK123';")); sg.addEventListener("abort", () => c.error(Object.assign(new Error("aborted"), { name: "AbortError" }))); } })); }
  if (u.includes("initDc") && process.env.INITMODE === "abort_unusable" && initN === 1) await sl(8000, o.signal);
  if (u.includes("initDc") && process.env.INITMODE === "abort_unusable" && initN <= (+process.env.UNUSABLE_N || 2)) return new Response("<html><title>x</title><script>var globalRepeatSubmitToken = 'TOKX'; var ticketInfoForPassengerForm=null; function f(){ return {a:1}; }</script>");
  if (u.includes("leftTicket/queryG") === false) await sl(LAT, o.signal);
  if (u.includes("leftTicket/queryG") || u.includes("leftTicket/queryZ")) { qgN++; if ((+process.env.Q403||0) >= qgN) return new Response("{}", { status: 403 }); if (process.env.CURL && u.includes("queryG")) return J({ c_url: "leftTicket/queryZ", status: false, httpstatus: 200, data: "", messages: "" }); if (process.env.QNODATA_MS && Date.now()-T0 < +process.env.QNODATA_MS) return J({ status: true, data: { result: [] } }); if ((+process.env.QSLOW||0) >= qgN) await sl(4000, o.signal); if (process.env.LATQ) await sl(+process.env.LATQ, o.signal); return J({ status: true, data: { result: [row()] } }); }
  if (u.includes("submitOrderRequest")) { if ((+process.env.SUBBUSY||0) >= subN) return J({ status: false, messages: [process.env.SUBMSG || "系统繁忙，请稍后重试！"] }); return J({ status: true }); }
  if (u.includes("initDc")) return new Response("var globalRepeatSubmitToken = 'TOK123'; var ticketInfoForPassengerForm={'queryLeftTicketRequestDTO':{'train_no':'T1','station_train_code':'" + train + "','from_station_telecode':'" + from + "','to_station_telecode':'" + to + "','ypInfoDetail':'YP'},'train_location':'H2','key_check_isChange':'KC','leftTicketStr':'LT'};");
  if (u.includes("getPassengerDTOs")) return J({ data: { normal_passengers: [{ passenger_name: "THANABAT SUWAROT", passenger_id_type_code: "B", passenger_id_no: "X1", allEncStr: "E1" }, { passenger_name: "SEEDA RATCHANEEKORN", passenger_id_type_code: "B", passenger_id_no: "X2", allEncStr: "E2" }] } });
  if (u.includes("checkOrderInfo")) { globalThis.__ck=(globalThis.__ck||0)+1; if ((+process.env.CHKBUSY||0) >= globalThis.__ck) return J({ status: true, data: { submitStatus: false, errMsg: "系统繁忙，请稍后重试！" } }); } if (u.includes("checkOrderInfo")) return J({ status: true, data: { submitStatus: true, canChooseSeats: "Y" } });
  if (u.includes("getQueueCount")) { qcN++; if ((+process.env.QCREF||0) >= qcN) return J({ status: false, messages: [process.env.QCMSG || "token invalid 重复提交"] }); if ((+process.env.QCBUSY||0) >= qcN) return J({ status: false, messages: ["系统繁忙，请稍后重试！"] }); if (process.env.PARREF && chkAtArrival) return J({ status: false, messages: ["非法请求"] }); if (process.env.PARBUSY && chkAtArrival) return J({ status: false, messages: ["系统繁忙，请稍后重试！"] }); } if (u.includes("getQueueCount")) return J({ status: true, data: { ticket: "3", count: "0", op_2: "false" } });
  if (u.includes("confirmSingleForQueue")) { confirms++; waitN = 0; cT=Date.now(); return J({ status: true, data: { submitStatus: true } }); }
  if (u.includes("queryOrderWaitTime")) {
    waitN++;
    if ((mode==="slowfail"||mode==="slowok") && confirms===1) { if (mode==="slowok" && Date.now()-cT>4000){orders.push("E1");return J({data:{waitTime:-1,orderId:"E999"}});} return J({data:{waitTime:-100}}); }
    const failing = mode === "failthenok" && confirms === 1;
    if (failing) { if (waitN < 3) return J({ data: { waitTime: -100 } }); cacheFail = true; return J({ data: { waitTime: -2 } }); }
    if (waitN < (+process.env.WAITOK||3)) return J({ data: { waitTime: -100 } });
    orders.push("E1"); return J({ data: { waitTime: -1, orderId: "E999" } });
  }
  if (u.includes("queryMyOrderNoComplete")) {
    globalThis.__omN = (globalThis.__omN||0) + 1; if ((+process.env.BASEFAIL||0) >= globalThis.__omN) return J({ status: false });
    const d = {}; const allO = (process.env.PRE ? ["PRE"] : []).concat(orders);
    if (allO.length) d.orderDBList = allO.map(s => ({ sequence_no: s }));
    else if ((mode==="slowfail"||mode==="slowok") && confirms===1) d.orderCacheDTO = (mode==="slowfail" && Date.now()-cT>3000) ? { status: 3, waitTime: -2, modifyTime:"T2", message: { message: "没有足够的票!" } } : { status: 1, waitTime: -100, requestTime:"T0" };
    else if (cacheFail) d.orderCacheDTO = { status: 3, waitTime: -2, message: { message: "没有足够的票!" } };
    return J({ status: true, data: d });
  }
  return J({});
};
globalThis.fetch = async (url, o) => { const n = String(url).split("/").pop().split("?")[0]; const t = Date.now() - T0; const isChk = String(url).includes("checkOrderInfo"); if (isChk) chkInflight++; let r; try { r = await realFetch(url, o); } finally { if (isChk) chkInflight--; } calls.push(n + "@" + t + "-" + (Date.now() - T0)); return r; };
(async () => {
  (0, eval)(code);
  await window.__run;
  const L = JSON.parse(store.API_LOG);
  const keys = ["mode","subRetry0_0","cUrl","pollStats0","noData0","ms_orderId","ms_getQueueCount0","qcRetry0_0","qcRetry0_1","fail0","fail1","fail2","initDiag0","initDiag1","initErr0","initErr1","retry_submitOrderRequest","retry_checkOrderInfo","chkRetry0_0","chkRetry0_1","vis0","checkOrderInfo0","slow_submitOrderRequest","lagMaxMs","parQC","worker","qcRetry0_0","baselineOrders","baselineLate","blockedPause0","WARN", "pick0", "pick1", "sending0", "confirm0", "w0_0", "queueFail0", "retrying", "sending1", "confirm1", "w1_0", "orderId", "note", "done", "error"];
  const o = {}; for (const k of keys) if (k in L) o[k] = L[k];
  console.log(JSON.stringify(o, null, 1)); console.log("workerMsgs:", globalThis.__wkN, "pollStats:", JSON.stringify(L.pollStats0)); console.log("orderProbes:", qlog.filter(x=>x==="queryMyOrderNoComplete").length, "queryG:", qlog.filter(x=>x==="queryG").length);
  console.log("confirms sent:", confirms, "orders:", orders.length);
  const g = n => calls.filter(c => c.startsWith(n + "@")).map(c => c.slice(n.length + 1));
  console.log("submit", g("submitOrderRequest"), "initDc", g("initDc"), "check", g("checkOrderInfo"), "qc", g("getQueueCount"), "confirm", g("confirmSingleForQueue"));
  console.log("hedge keys:", Object.keys(L).filter(k => /hedge|parQC|preConfirm|ms_getQueueCount0|ms_confirm0|initErr/.test(k)).map(k => k + "=" + JSON.stringify(L[k])).join(" "));
})();
