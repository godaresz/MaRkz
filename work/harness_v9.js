const fs = require("fs");
const file = process.argv[2];
let code = fs.readFileSync(file, "utf8").replace(/RELEASE_Z: "[^"]+"/, 'RELEASE_Z: "2020-01-01T00:00:00Z"');
const store = {}; globalThis.sessionStorage = { getItem: k => (k in store ? store[k] : null), setItem: (k, v) => { store[k] = String(v); }, removeItem: k => { delete store[k]; } };
globalThis.window = globalThis;
const mode = process.argv[3] || "failthenok"; // failthenok | okfirst
let confirms = 0, orders = [], cacheFail = null, qlog = [];
const train = (code.match(/TRAINS: \["([^"]+)"/) || [])[1], from = (code.match(/FROM: \["(\w+)"/) || [])[1], to = (code.match(/TO: \["(\w+)"/) || [])[1];
const row = () => { const a = new Array(40).fill(""); a[0] = "SECRET%2B"; a[3] = train; a[6] = from; a[7] = to; a[11] = "Y"; a[30] = "5"; a[31] = "3"; return a.join("|"); };
const J = o => new Response(JSON.stringify(o), { status: 200 });
let waitN = 0;
globalThis.fetch = async (url, o = {}) => {
  const u = String(url), body = o.body || "";
  qlog.push(u.split("/").pop().split("?")[0]);
  if (u.includes("leftTicket/queryG")) return J({ status: true, data: { result: [row()] } });
  if (u.includes("submitOrderRequest")) return J({ status: true });
  if (u.includes("initDc")) return new Response("var globalRepeatSubmitToken = 'TOK123'; var ticketInfoForPassengerForm={'queryLeftTicketRequestDTO':{'train_no':'T1','station_train_code':'" + train + "','from_station_telecode':'" + from + "','to_station_telecode':'" + to + "','ypInfoDetail':'YP'},'train_location':'H2','key_check_isChange':'KC','leftTicketStr':'LT'};");
  if (u.includes("getPassengerDTOs")) return J({ data: { normal_passengers: [{ passenger_name: "THANABAT SUWAROT", passenger_id_type_code: "B", passenger_id_no: "X1", allEncStr: "E1" }, { passenger_name: "SEEDA RATCHANEEKORN", passenger_id_type_code: "B", passenger_id_no: "X2", allEncStr: "E2" }] } });
  if (u.includes("checkOrderInfo")) return J({ status: true, data: { submitStatus: true, canChooseSeats: "Y" } });
  if (u.includes("getQueueCount")) return J({ status: true, data: { ticket: "3", count: "0", op_2: "false" } });
  if (u.includes("confirmSingleForQueue")) { confirms++; waitN = 0; return J({ status: true, data: { submitStatus: true } }); }
  if (u.includes("queryOrderWaitTime")) {
    waitN++;
    const failing = mode === "failthenok" && confirms === 1;
    if (failing) { if (waitN < 3) return J({ data: { waitTime: -100 } }); cacheFail = true; return J({ data: { waitTime: -2 } }); }
    if (waitN < 3) return J({ data: { waitTime: -100 } });
    orders.push("E1"); return J({ data: { waitTime: -1, orderId: "E999" } });
  }
  if (u.includes("queryMyOrderNoComplete")) {
    const d = {};
    if (orders.length) d.orderDBList = orders.map(s => ({ sequence_no: s }));
    else if (cacheFail) d.orderCacheDTO = { status: 3, waitTime: -2, message: { message: "没有足够的票!" } };
    return J({ status: true, data: d });
  }
  return J({});
};
(async () => {
  (0, eval)(code);
  await window.__run;
  const L = JSON.parse(store.API_LOG);
  const keys = ["baselineOrders", "pick0", "pick1", "sending0", "confirm0", "w0_0", "queueFail0", "retrying", "sending1", "confirm1", "w1_0", "orderId", "note", "done", "error"];
  const o = {}; for (const k of keys) if (k in L) o[k] = L[k];
  console.log(JSON.stringify(o, null, 1)); console.log("confirms sent:", confirms, "orders:", orders.length);
})();
