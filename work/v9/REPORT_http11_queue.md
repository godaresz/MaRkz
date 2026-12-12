# HTTP/1.1 queue 4.7 s ใน v9b (อ่านอย่างเดียว ไม่แตะ 12306)

ฐาน: /home/claude/out/v9/leg_v9b_template.js + logs 11 ธ.ค. (run ของ v8, ไม่มี log "net")
ข้อจำกัด: ไม่มี log DRY 15:45 ที่มี queuedTop3Ms ในโฟลเดอร์ logs มีแต่ตัวเลขที่ผู้ใช้บอก -> ข้อสรุปด้านล่างเป็น "สมมติฐานจากโค้ด" ยังไม่พิสูจน์

## 1) ตัวเลข queuedTop3Ms เชื่อได้แค่ไหน
- โค้ด (บรรทัด finally): requestStart - startTime ของทุก request ที่ URL มี /otn/ ตลอดทั้งรัน
- ค่านี้รวม: รอช่อง 6 connection + DNS + TCP + TLS (ก่อน requestStart) ไม่ได้แยก
- รวม polls ทั้งหมด (146+ ครั้งตอน retry) ไม่ใช่เฉพาะสายจอง -> top3 อาจเป็น poll ตอนเซิร์ฟเวอร์ช้า ไม่ใช่ submit/initDc
- initDc 3.4 s: สายจองเรียงลำดับ (submit -> initDc) ไม่มีคู่แข่งในสายเอง จึงน่าจะเป็นเซิร์ฟเวอร์ช้า ไม่ใช่ queue (log 11 ธ.ค.: initDc 1.17 s ในรอบจริง, C88 0.8 s)
- DRY 15:45 อาจมี tracker/keep-alive ของผู้ใช้วิ่งอยู่ (หยุดเฉพาะ ±5 นาทีรอบเวลาปล่อย) ทำให้ DRY แย่กว่ารันจริง

## 2) ใครแย่ง 6 ช่องของ kyfw.12306.cn (ช่องนับต่อ host ทั้งโปรไฟล์ Chrome ทุกแท็บ/หน้าต่าง รวมกัน)
| ผู้ใช้ช่อง | ที่ไหนในโค้ด | หมายเหตุ |
|---|---|---|
| poll queryG | main loop MAX_INFLIGHT 4 (บรรทัด ~176) | ปกติไม่เกิน 4 |
| poll ช่วง warm/pre | บรรทัด ~166 `fire()` ไม่เช็ค inflight | ตอน left<2.5 s ยิงทุก 300 ms ไม่จำกัด; server ช้า 1-3 s -> ค้างได้ 6-10 ตัว, ส่วนเกินนอนคิวใน Chrome และ latency ของ poll รวมเวลาคิว (pick poll 1.37 s, max 3.2 s) |
| prefetch getPassengerDTOs + hedge | refresh()/hedge HEDGE_MS 1800 | C88: pp0 ใช้ 5.9 s, hedge ตัวที่ 2 เปิดอีก socket; ทำก่อนปล่อย (left>8 s) จึงไม่ชนตอน pick |
| probe queryMyOrderNoComplete | baseP/lateP/slow_ ที่ 4 s | 1 ช่องเป็นช่วงสั้น |
| สายจอง | submit -> initDc -> checkOrderInfo || getQueueCount (PAR_QC) -> confirm | สูงสุด 2 ช่องพร้อมกัน |
| หลัง confirm | queryOrderWaitTime ทุก 0.5 s + queryMyOrderNoComplete ทุก 1.5 s | ไม่กระทบ pick->confirm |
| ภายนอกสคริปต์ | tracker, keep-alive, แท็บ 12306 อื่น, หน้า 12306 เองที่มี XHR heartbeat, extension | นับรวมในโควตาเดียวกัน |

ตอน pick: โค้ดสั่ง abort poll ที่ค้างทั้งหมด (บรรทัด 157, 179) -> ถูกแล้ว แต่ใน HTTP/1.1 การ abort กลางทาง = ปิด socket ทิ้ง ช่องว่างแต่ socket ต้องเปิดใหม่ (TCP+TLS ไทย->จีน หลายรอบ RTT) = ส่วนที่เข้า "queued" ของ submit/initDc/checkOrderInfo/getQueueCount ที่ไปใช้ socket ใหม่. นี่คือกลไกที่น่าสงสัยที่สุด (ยังไม่พิสูจน์)
polls ที่จบเองตามปกติคืน socket ที่อุ่นอยู่ให้ ไม่เสีย handshake

HTTP/2: 170/249 เป็น http/1.1 แสดงว่าบาง connection ได้ h2 บางอันไม่ได้ (น่าจะต่างกันตาม IP/edge ที่ DNS ให้) หน้าเว็บบังคับเองไม่ได้ ไม่มีโฮสต์อื่นที่ใช้แทนได้ (cookie/secretStr/CORS ผูก kyfw.12306.cn) -> ไม่แนะนำ

## 3) ข้อเสนอเรียงตามคุ้ม/เสี่ยง

### A. (ความเสี่ยงต่ำสุด, ทำก่อน) เพิ่ม log แยกสาเหตุ ไม่เปลี่ยนพฤติกรรม
แทน queuedTop3Ms: เก็บเฉพาะสายจอง + จำนวน fetch ของเราที่ค้างตอน pick
```diff
-try { const rs = performance.getEntriesByType("resource").filter(e => e.name.indexOf("/otn/") >= 0), pr = {}; ...
+try { const rs = performance.getEntriesByType("resource").filter(e => e.name.indexOf("/otn/") >= 0), pr = {};
+  rs.forEach(e => { const k = e.nextHopProtocol || "?"; pr[k] = (pr[k] || 0) + 1; });
+  const chain = /submitOrderRequest|initDc|checkOrderInfo|getQueueCount|confirmSingleForQueue|getPassengerDTOs/;
+  P("netChain", rs.filter(e => chain.test(e.name)).map(e => [e.name.split("/").pop(), e.nextHopProtocol,
+    Math.round(e.startTime - t0Perf), Math.round(e.domainLookupEnd - e.domainLookupStart), Math.round(e.connectEnd - e.connectStart),
+    Math.round(e.requestStart - e.fetchStart), Math.round(e.responseStart - e.requestStart)]));
```
(t0Perf = performance.now() ที่บรรทัด t0). และที่จุด pick: `P("inflightAtPick"+at, [inflight, live.size])`
ตัดสินได้ว่า "queue" = รอช่อง หรือ connect/TLS (connectEnd-connectStart > 0 = socket ใหม่)

### B. จำกัด poll ช่วง warm/pre ให้เคารพ MAX_INFLIGHT (ความเสี่ยงต่ำ)
```diff
-if (warmN < 6 || left < C.WARM_MS) { warmN++; fire(); await sleep(300); } else { if (left < C.PRE_MS && now() - preAt > C.PRE_STEP_MS) { preAt = now(); fire(); } ...
+if (warmN < 6 || left < C.WARM_MS) { warmN++; if (inflight < C.MAX_INFLIGHT) fire(); await sleep(300); } else { if (left < C.PRE_MS && now() - preAt > C.PRE_STEP_MS && inflight < C.MAX_INFLIGHT) { preAt = now(); fire(); } ...
```
ผล: ไม่เกิน 4 poll ค้าง เหลือ >=2 ช่องว่างเสมอ; poll ไม่นอนคิวจนอ่านผลช้า. ข้อเสีย: ถ้าเซิร์ฟเวอร์ช้ามาก จะยิง poll น้อยลงเล็กน้อยช่วงก่อนปล่อย (ไม่ได้ลดอัตราโดยปกติ; ลดภาระ = ลดเสี่ยงโดนบล็อกด้วย)

### C. fetch priority: poll = low, สายจองยัง high (ความเสี่ยงต่ำ-กลาง)
```diff
-const resp = await fetch(QURL(), { credentials: "include", cache: "no-store", signal: ac.signal });
+const resp = await fetch(QURL(), { credentials: "include", cache: "no-store", priority: "low", signal: ac.signal });
```
สายจองมี priority:"high" อยู่แล้ว (บรรทัด 27). Chrome เรียง request ที่รอคิวตาม priority ดังนั้นถ้ามีการรอช่อง สายจองแซง poll. ข้อควรระวัง: Chrome จำกัด low-priority บางกรณี และ poll ที่ low อาจถูกแซงโดย prefetch ก่อนปล่อย -> ทดสอบใน DRY วันปล่อยจริง (12 ธ.ค.) ดู pollStats latMed ไม่แย่กว่าเดิม (เดิม 340-450 ms). ถ้าแย่กว่า ให้ถอดบรรทัดนี้
ไม่ใช้ `keepalive:true` (จำกัด body 64KB, ไม่ได้ช่วยคิว, ซ้อนกับ abort)

### D. ตอน pick ไม่ abort poll ทั้งหมดทันที แต่ปล่อยให้เหลือ 1-2 ตัวจบเอง (เพื่อรักษา socket อุ่น) (ความเสี่ยงกลาง, ต้องมีผล log A ก่อน)
```diff
-for (const a of live) a.abort(); wake(); }
+// keep newest-2 polls alive (they finish by themselves; 'if (pick) return' already ignores their data)
+{ const arr = [...live]; arr.slice(0, Math.max(0, arr.length - 2)).forEach(a => a.abort()); } wake(); }
```
และบรรทัด 179 (หลัง loop) ปรับเหมือนกัน. ผลข้างเคียง: poll ที่ค้างยังกินช่อง 1-2 ช่องระหว่าง submit; ถ้าเซิร์ฟเวอร์ช้า poll ค้างได้ 3-6 s (POLL_TMO_MS 6000) -> ต้องมี timeout สั้นลงสำหรับตัวที่ปล่อยไว้ (เช่น abort หลัง 1.5 s จาก pick) -> ซับซ้อน ไม่แนะนำถ้า A/B/C ลด queue ได้พอ

### E. ภายนอกสคริปต์ (ไม่เสี่ยงโค้ด, น่าจะได้ผลมาก)
1. หน้าต่าง/โปรไฟล์ Chrome แยก มีแค่แท็บจองแท็บเดียว. ปิดแท็บ 12306 อื่น + extension (tracker/keep-alive ของผู้ใช้อยู่โปรไฟล์เดียวกันหรือไม่ ตรวจ)
2. หยุด tracker/keep-alive ตามกฎเดิม ±5 นาทีรอบปล่อย (ห้ามหยุดนานกว่านี้, ห้ามทำข้อมูล seat หาย)
3. DRY ก่อนปล่อย 12 ธ.ค. ให้เทียบ 2 แบบ: (ก) tracker เปิด (ข) tracker หยุด เพื่อรู้ว่า 4.7 s เป็นของ tracker หรือไม่

## 4) ลำดับแนะนำ
1. A (log) + E (สภาพแวดล้อม) -- ทำทันที ไม่เสี่ยง
2. B -- แก้ช่องโหว่ชัด ๆ (fire ไม่จำกัด)
3. C -- ทดสอบใน DRY แล้วค่อยเปิด; ถ้า poll latency แย่ลง ถอด
4. D -- ไม่ทำ เว้นแต่ log A ชี้ว่าเสีย connect/TLS หลัง pick จริง
PAR_QC ใช้ 2 socket พร้อมกัน; ถ้า A ชี้ว่าต้อง socket ใหม่ทั้งคู่ ให้ลองตั้ง PAR_QC 0 เทียบ (เร็ว ~0.5 s ได้ vs เสีย handshake) -- ตัดสินจากข้อมูล ไม่เดา

## 5) ห้ามเปลี่ยน
- POLL_TMO_MS 6000 (ผู้ใช้ยืนยัน), CLASS_ORDER ["first","second"] (C441/C88 15 ธ.ค.)
- ไม่ auto แยกเหลือผู้โดยสาร 1 คน; ชั้น 2 ต้อง D+F (CHOOSE second 1D1F)
- ไม่จ่ายเงิน/ไม่ยกเลิกออเดอร์; ไม่ hedge submitOrderRequest/confirmSingleForQueue (เสี่ยงออเดอร์ซ้ำ; SUB_HEDGE_MS 0, ni(...confirm, canRetry=false) คงเดิม)
- ไม่เพิ่มอัตรา poll/MAX_INFLIGHT (เสี่ยงโดน 403/429 บล็อก); B ลดอย่างเดียว
- ไม่ย้ายไปโฮสต์อื่น, ไม่ส่ง submit ก่อนเปิดขาย (ไม่มี secretStr)
- ไม่แก้ไฟล์ต้นฉบับ v8/v9 -- ข้อเสนอเป็น diff ให้ผู้ใช้อนุมัติก่อนแก้ mk_v9b.py/template
