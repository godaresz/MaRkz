# Team Dev review: 12306 booking scripts v9 (อ้างบรรทัดจาก v9/leg2_C441_v9.js; ไฟล์ leg1/3/4 เหมือนกันทุกบรรทัด)

## สถานะการตรวจ
- ทดสอบจริงด้วย mock harness (copy ไป /tmp/h): v9 เดิมจำลองบั๊ก C88 ซ้ำได้ ("an order EXISTS" ทั้งที่ queue ยังประมวลผล / ไม่มีออเดอร์ ไม่ retry), แพตช์ที่เสนอผ่าน 4 สถานการณ์ (slowfail, slowok, failthenok, okfirst)
- harness เป็นของจำลอง ไม่ได้ยืนยันพฤติกรรมจริงของเซิร์ฟเวอร์ 12306 (เช่น เวลาที่ cache เป็น status 3, ความหมาย waitTime -100)
- ข้อเสนอเรื่องความเร็วก่อน confirm (ข้อ 2) เป็นการวิเคราะห์จาก log/workbook เท่านั้น ยังไม่ได้ทดสอบ

## 1) ช่วง wait/queue (ลำดับตามผลต่อความสำเร็จ/ความเสี่ยง)
ปัญหาหลักจาก log:
- C88: queryOrderWaitTime = -100 ตลอด 20 s; บรรทัด 233 newOrder() นับ orderCacheDTO ที่ status!=3 (ยังประมวลผล) เป็น "ออเดอร์" (ids() บรรทัด 75) จึงไม่ retry; ต่อมา cache เป็น status 3 ไม่มีออเดอร์
- C441: confirm->orderId 20.9 s ชิดขอบ WAIT_MAX_MS 20000 (บรรทัด 13) เกือบหลุดเป็น false negative
- C86: เซิร์ฟเวอร์ตอบ fail ที่ ~+10 s (requestTime 14:30:28 -> modifyTime 14:30:38) แต่ queryOrderWaitTime ยังเห็น -100 จนจบ log (ที่เห็น w0..w7 = 0.3-8.3 s) => ดูเหมือน wait API ไม่บอก fail; ต้องโพล queryMyOrderNoComplete (สมมติฐานจาก log ยังไม่ยืนยันกับเซิร์ฟเวอร์จริง)

ข้อเสนอ:
- A (สำคัญสุด, ลดเวลา rebook ได้ราว 10 s เมื่อ fail แบบ C86/C88 และกัน false "EXISTS"): แยก 3 สถานะของ cache: order (orderDBList ใหม่) / fail (status 3 หรือ waitTime -2 และ modifyTime ต่างจากก่อน confirm) / pending (อื่นๆ). ระหว่างลูป wait ให้โพล queryMyOrderNoComplete ทุก ~2 s (ทุกรอบที่ 4). เจอ fail -> retry ทันที; เจอ order -> จบ; pending หลังหมดเวลา -> ห้าม retry, รายงานว่ายังประมวลผล
- B: WAIT_MAX_MS 20000 -> 60000 (บรรทัด 13) และ `i < 60` -> `i < 200` (บรรทัด 222) เพราะ 60 รอบ x 0.5 s = 30 s ตัดก่อน; ค่า 60 s เป็นค่าประมาณ ไม่มีข้อมูล latency สูงสุดจริง
- C (กัน duplicate): ใน v9 บรรทัด 234 ตัดสิน "queueFail" จาก status 3 โดยไม่เทียบเวลา; หลัง retry รอบ 2 ถ้า cache status 3 ของรอบ 1 ยังค้าง จะคิดว่ารอบ 2 fail ทั้งที่รอบ 2 อาจยังประมวลผล -> confirm ซ้ำ = เสี่ยงสร้างออเดอร์ซ้ำ. แพตช์ใช้ modifyTime/requestTime ก่อน confirm เป็น baseline
- rebook เมื่อ status 3: v9 ทำอยู่แล้ว (ATTEMPTS 4, harness failthenok ผ่าน) แพตช์เพิ่มแค่ให้ตรวจเร็วขึ้น

### Patch (ทดสอบแล้วกับ mock; สคริปต์สร้างอยู่ /tmp/h/mkpatch.js, ผลอยู่ /tmp/h/leg2_patched.js, ไม่ได้แก้ไฟล์เดิม)
1. ก่อนบรรทัด 83 (`const ordTxt`) เพิ่ม:
```js
const cst = async cm => { try { const q = await post("queryOrder/queryMyOrderNoComplete", { _json_att: "" }, { ms: 2500, tag: "C" }); const d = q.j && q.j.status && q.j.data; if (!d) return null;
if ((d.orderDBList || []).some(o => !(base || []).includes(o.sequence_no || JSON.stringify(o).slice(0, 60)))) return { k: "order" };
const c = d.orderCacheDTO; if (!c) return { k: "none" };
if ((c.status === 3 || c.waitTime === -2) && String(c.modifyTime || c.requestTime) !== cm) return { k: "fail", m: (c.message && c.message.message) || "queue failed" };
return { k: "pending", cm: String(c.modifyTime || c.requestTime) }; } catch (e) { return null; } };
```
2. บรรทัด 212 `confSent = true; SS.setItem(...)` นำหน้าด้วย:
```js
const c0 = await cst(""); const cm0 = c0 && c0.k !== "none" ? (c0.cm || "stale") : "";
```
   (ข้อควรระวัง: เพิ่ม 1 request ก่อน confirm ~0.3-0.9 s; ถ้าไม่อยากเสียเวลา ให้ยิง cst("") คู่ขนานกับ getQueueCount (บรรทัด 202) แล้ว await ก่อน confirm. ถ้า cache เป็น status 3 เก่า cm0="stale" ซึ่งจะไม่ตรง modifyTime ใหม่ จึงแยกได้)
3. บรรทัด 226 (ก่อน `const wd = ...`) เพิ่ม:
```js
if (i % 4 === 3) { const s2 = await cst(cm0); if (s2 && s2.k === "order") { gotOrd = 1; break; } if (s2 && s2.k === "fail") { cfail = s2.m; break; } }
```
   และบรรทัด 221 ขึ้นต้น `let gotOrd = 0, cfail = null, gotId = null, ...`; บรรทัด 222 `i < 200`; บรรทัด 13 `WAIT_MAX_MS: 60000`
4. ก่อนบรรทัด 232 (`if (gotId)`):
```js
if (cfail) { P("queueFail" + at, cfail); return { retry: true, ex: null, why: "queue failed after confirm: " + cfail }; }
if (gotOrd && !gotId) { P("done", "order found in My Orders (no orderId via wait API); order UNPAID: pay it yourself"); return {}; }
```
5. ก่อนบรรทัด 233 (`const ex = await newOrder(...)`):
```js
const fin = await cst(cm0); if (fin && fin.k === "pending") { P("done", "queue STILL PROCESSING after wait; no retry (duplicate risk). CHECK 12306 My Orders NOW"); return {}; }
```
ผล mock: v9 เดิม slowfail/slowok -> "an order EXISTS" (ซ้ำบั๊ก C88); แพตช์ (WAIT_MAX 7000 ใน mock): slowfail -> queueFail -> retry -> orderId (confirms 2, orders 1); slowok -> orderId (confirms 1); failthenok/okfirst ผ่านเหมือนเดิม; WAIT_MAX สั้นเกินใน mock -> "STILL PROCESSING" ไม่ retry

หมายเหตุ: ids() บรรทัด 75 และ ni() บรรทัด 89-93 (ช่วงก่อน confirm) คงนับ cache pending เป็นออเดอร์ได้ (ปลอดภัยไว้ก่อน) ไม่ต้องแก้

## 2) ความเร็วก่อน confirm / การเห็นที่นั่งก่อน (วิเคราะห์เท่านั้น ยังไม่ทดสอบ)
เรียงตามผลที่คาด:
1. เห็นที่นั่งช้า +25-27 s (C86, C441) แต่ C88 +0.7 s => น่าจะเป็นความหน่วงฝั่งเซิร์ฟเวอร์/cache ของขบวนนั้น หรือ poll ถูก throttle (26/30 abort ที่ 3 s ใน C86; C441 abort 3) ยังแยกสาเหตุไม่ได้ ข้อเสนอ: log latency ต่อ poll (เวลา/สถานะ/ขนาด) ใน fire() บรรทัด 129-139 เพื่อรอบทดสอบหน้า; เปรียบเทียบ timeout 3000 (บรรทัด 129) กับ 5000 และ MAX_INFLIGHT 4 กับ 2 (บรรทัด 12) ใน DRY/ก่อนเวลาปล่อย ไม่ควรเดาแก้ก่อนมีข้อมูล เพราะเพิ่ม inflight อาจทำให้ถูก 403/429 มากขึ้น (โค้ดมี blocked หลัง 6 ครั้ง)
2. getQueueCount (~0.8-0.9 s ทุกรอบ, บรรทัด 202) ใช้แค่เช็ค op_2 (คิวยาวกว่าที่นั่ง); อาจยิงคู่ขนานกับ confirm เพื่อประหยัด ~0.8 s แต่ไม่รู้ว่าเซิร์ฟเวอร์ผูก confirm กับการเรียก getQueueCount ก่อนหรือไม่ และ confirm ไม่มี DRY ทดสอบได้ -> ไม่แนะนำให้ทำในวันจริงโดยไม่ทดสอบ
3. checkOrderInfo ช้าสุดใน v8 (C86 2.5 s ใน run จริง, ปกติ 0.66-1.7 s ตาม workbook ชุด 5); v9 ส่งล่วงหน้าตอนได้ token จาก initDc (บรรทัด 173) ดีอยู่แล้ว; อย่ากลับไปซ้อนกับ getPassengerDTOs (workbook: v5-v7 ค้าง 4-10 s)
4. ย้ายก่อนเวลาปล่อยไม่ได้: submitOrderRequest ต้องใช้ secretStr จากผล query, initDc ต้องหลัง submit; ส่วนที่ทำก่อนแล้ว: passenger prefetch (บรรทัด 103-104), ทำ connection ให้อุ่นด้วย warm poll (บรรทัด 142-148)
5. startup burst: ใน C86 ขั้น prefetch/probe ค้าง 3-6 s (spike getPassengerDTOspp0 5.9 s, C441 4.8 s) ถ้า prefetch ล้มเหลวจะไม่มี early check -> ช้าลง ~1 s+ ; ข้อเสนอ: เริ่มสคริปต์เร็วขึ้น (ก่อนปล่อย >=60 s; ตอนนี้ refresh ทำเมื่อ left>8000 ms ทุก 120 s บรรทัด 146) เพื่อให้ prefetch เสร็จและเก็บ cache ไว้ใน CACHE_MAX_MS 240 s
6. WAIT_FIRST_MS/WAIT_MS (250/500) ไม่ทำให้ออเดอร์เร็วขึ้น เวลา confirm->orderId เป็นของเซิร์ฟเวอร์ (C441 20.9 s; C86 fail ที่ 10 s) ประหยัดได้เฉพาะการตรวจ fail เร็วขึ้น (ข้อ 1A)
7. เวลา pre-confirm จริงในวันทดสอบ: C441 pick->getQueueCount ~3.4 s, pick->confirm ~4.1 s; C88 ~3.0 s / 3.7 s; C86 6.2 s (workbook 6 ธ.ค. v8 median 3.5 s) ยังอยู่ในช่วงผันผวนของเซิร์ฟเวอร์ ตัวอย่างจริงน้อย (3 run)

## 3) ความถูกต้อง/เสี่ยงออเดอร์ซ้ำ
- stale status-3 cache (ข้อ 1C) = ความเสี่ยงสำคัญสุดของ retry ใน v9
- guard CK (บรรทัด 17-18, 212) ตั้งตอนส่ง confirm ครั้งแรก กันรันซ้ำ 1 ชม. ต่อ DATE+FROM+TO (ไม่แยกตามขบวน); หลัง fail ที่ queue แล้วอยากรันใหม่ต้องล้าง sessionStorage เอง (ตั้งใจ) ใน retry ภายในสคริปต์ไม่ถูกเช็ค ซึ่งถูกต้อง
- confirm timeout/ตอบไม่สะอาด (lost): ni() ใช้ canRetry=false และเช็คออเดอร์ก่อนเสมอ ปลอดภัย
- ก่อน retry รอบถัดไป v9 เรียก newOrder() (บรรทัด 255 ใน v9 = ลูป at) ถ้า cache ยัง pending จะเป็น "EXISTS" และหยุด retry = ปลอดภัยแต่ conservative; แพตช์ข้อ 1A/1C ทำให้ถึงตรงนี้ด้วย cache pending เฉพาะกรณีที่ยังประมวลผลจริง
- passenger cache: build() จับชื่อแบบ exact หรือ startsWith ของชื่อที่ถูกปิดบัง (>=4 ตัว) และต้องตรง 1 รายการ; early check ถูก "validated by server" ทุกรอบที่ทดสอบ; stale cache >240 s ไม่ใช้ ดี
- ไม่มีส่วนใดชำระเงิน/ยกเลิก/ล็อกอินอัตโนมัติ; ออเดอร์ unpaid ต้องจ่ายเอง; ไม่แนะนำเพิ่มสิ่งเหล่านี้

## 4) Verified vs reasoning
- Verified (mock harness): v9 failthenok/okfirst ผ่าน; v9 ซ้ำบั๊ก C88 ใน slowfail/slowok; แพตช์ 5 จุดผ่าน syntax check และ 4 สถานการณ์ข้างต้น
- ไม่ verified: ความหมาย/พฤติกรรมจริงของ waitTime -100 และเวลาที่ cache เปลี่ยนเป็น status 3, ผลของ timeout/inflight ต่อการเห็นที่นั่ง, การขนาน getQueueCount กับ confirm, ค่า WAIT_MAX 60 s ว่าเพียงพอ, ฟิลด์ modifyTime/requestTime ของ orderCacheDTO ว่ามีเสมอ (log C86 มีทั้งคู่ในรูป Beijing time string)
