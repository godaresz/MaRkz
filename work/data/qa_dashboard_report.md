QA REPORT - 12306 dashboard (dash/index.html). Tested with Playwright/Chromium 158, stub window.claude.use('db'). Files not modified. Scratch: /tmp/qa (t.py, run1-3.py)

CRITICAL
C1 XSS via live ev (and any non-cell field). Lines 282, 324 (+ drawLog 231 for A): e.train, e.day, e.t.slice, e.rk/route (fallback when not in rn), txt(from/to), cls(from/to) go raw into innerHTML (class attr too).
  Repro: push ev [{t:'2026-12-11 14:20', rk:'<img src=x onerror=window.__xss=1>', day:'<img ..>', train:'<img ..>', from:..., to:'"><svg onload=...>'}] -> window.__xss===1, 6 injected img/svg nodes in #lg/#exlg.
  Fix: add esc(s)=String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';') and wrap every interpolated value; validate in mergeEv: t matches /^\d{4}-\d\d-\d\d \d\d:\d\d/, rk in RT map, train in MAINT/C452, day integer 10..31, from/to match /^(\*?x|\*?\d+x?|Y|N|NA|ERR)(\/(...))?$/ else drop the event. Also set cls only from whitelist (it is, but from-value text is not).

MAJOR
M1 Live overlay destroys past-day display. applyLive 327-333: className rebuilt to 'g <v-cls> [two] lk' and .pt removed. Past cells (ERR/NA with P.lastreal, shown as last real value 'Y09:13' dashed) become 'ERR'/'NA' grey on the first snapshot (e.g. KMMLHM|C86|11, LHMEUM|C441|10; ~24 cells). Expected: keep last-real display (re-run isPast logic when v is ERR/NA and P.lastreal[k] exists).
M2 Live overlay wipes change markers on ALL cells even when nothing changed: classes up/dn/rec/rup/rdn/past dropped (e.g. 'g v-m up rec rup lk' -> 'g v-m lk'), tooltips (title) stay stale ('ไม่เปลี่ยน' / 'รอบแรก X -> ตอนนี้ Y' now wrong). Fix: only touch v-* / two / sm classes via classList (remove old v-*, add new), recompute up/dn vs P.first[k]; update title.
M3 Stale snapshot overrides newer embedded data. onDoc never compares d.t with embedded P.updated. Repro: push doc with t=2026-12-10T01:00Z and F all 'N' (page updated 12-11 13:57) -> all cells become N; badge says 'อัปเดต 08:00' but colour/age still computed from newer UP (green/amber "25 min ago"). Fix: if liveT < UP-built time, ignore doc (or at least not apply cells); compute badge text from UP, not __LT.
M4 Realtime does not cover the key use case (new days opening). (a) Ext tab merged column (line ~212) and main-grid columns >MAXD have no data-k (90 of 240 expected cells missing; e.g. no td for KMMLHM|C86|26). Repro: push E['26'] C86='3' -> zero DOM change anywhere (before==after). (b) #real status cards (REAL, line ~335), #cards, #tbn/#tb3n counts, exsum, #exop (opened list), #df diff table are never refreshed from live. Fix: on live doc re-render those sections from merged state (P.grid/P.ext.latest overwritten from LV) instead of patching text; or minimally show a banner 'new day opened - reload'.
M5 One bad event discards all events. mergeEv has no per-entry try; null entry / numeric from/to throw (sc() calls v.split) -> catch(e2){} swallows -> good event after bad one ({null, valid}) not shown (lg 200 -> 200, expected 201). Also onDoc: any throw in applyLive (non-string value) aborts before meta/age/ev update, leaving half-applied cells. Fix: per-entry try/continue, coerce String() on all values at decode.

MINOR
m1 t validation: d.t=null -> new Date(null)=1970 -> meta 'ข้อมูลสด 1970-01-01', badge '07:00'; t=12345 same; t=2099 -> age 0 forever (badge green, never stale). Fix: require typeof t==='string' && ISO regex && t<=now+5min.
m2 decF (302) no cap: F='Y~1e9' froze page ~4 s (1e9 pushes), larger -> OOM. Fix: n=Math.min(+n,196), require /^\d+$/ and abort when o.length>196.
m3 First snapshot chsum shows static time ('ล่าสุด 13:57') because liveT is set after mergeEv (lines 316 vs 342); second snapshot shows live time -> non-idempotent text. Fix: set liveT before mergeEv.
m4 '*x' rendering: txt() strips trailing x -> '*' (live ext cells show '*' instead of 'รอเปิด'; log rows from '*x' show '*'; '*x/*x' -> '*x/*'). ERR in ext cells shows 'ERR' instead of 'ยังไม่เปิด'. Fix: txt: v.replace(/x$/,'') only for /^\d+x$/; in applyLive reuse the static label logic for d>23.
m5 sc('-') -> 0 (grey 'N' colour for '-'), '' and unknown strings ('abc') render as plain v-NA with raw text; harmless but inconsistent. E keys not validated (day '10' would overwrite main grid; any key accepted). Fix: accept only 24..31.
m6 No visible indicator when live is active but overlays stale (no live age separate from history age); meta says history updates every 15 min.
m7 #age has role=status and is rewritten every 30 s (age() 177) -> screen readers re-announce every 30 s. Fix: only set textContent when changed, or aria-live=off with a separate sr-only update.
m8 Duplicate d.ev dedupe vs static is by minute (slice 0,16) - OK - but static events capped at 200 (mk_dash.py:136); older duplicates beyond the cap are re-added as 'new' if live ev lists them. Low risk.

NIT
n1 Dead code: LK/ORD, empty loop line 337, vars notOpen/real (328-329) unused.
n2 s.data() evaluated outside try in boot (line 345 onSnapshot callback) - throw would be uncaught; no unsubscribe/retry if claude not ready at load.
n3 Filter buttons .f lack aria-pressed; tables lack scope/caption; colour is the only seat-level cue (text value is present, so OK).
n4 Real cards/pill use P.grid only for status; label 'ยังไม่เปิดขาย' stays until rebuild (see M4).

VERIFIED OK
- Live index math: bases 0/28/84/140, strides 2/4/4/4, total 196 = 14 days*14 trains; round-trip of embedded state through RLE gives identical cells for valid days. C452 (22 values) and E (14 values, days 24-31) mapping correct.
- Wrong-length F ignored completely (cells, meta unchanged, no errors). Short/long E rows and C ignored per-field, no errors. Malformed F (number/object) ignored.
- db unavailable: use()->null, use() rejects, use() throws sync, window.claude={} : no console/page errors, static page intact (200 log rows, static meta).
- Static render without stub: 240 data-k cells (main grid 10-25, ext tab 24-31 opened/not-opened incl. C452 row, days 10-23 C452); no extras; tabs, filters (all/up/down/key) work; #hash tabs fine.
- Valid snapshot: changed cells updated with correct v-Y/v-m/v-l/v-c/v-N/v-NA, 'two' class for N/N, Y/3; log +2 rows (dup of static C988 event correctly deduped, same-minute w/ seconds in ext events deduped), newest-first order, up/down tags correct, exlg +1, age badge 'อัปเดต 14:30 · 0 นาที' green, meta line live.
- Idempotent: 3x same snapshot -> same rows/cells; 300 snapshots 2.3 s, DOM nodes +10 only (new events), 1 subscription, no handler growth.
- Cell values from live (F/E/C) go through textContent/className whitelist: HTML injection strings in values rendered as text, no element created.
- Mobile 390 and 320 px: documentElement/body scrollWidth == viewport on all three tabs after live push; card layout for logs OK.
- cls/sc mapping: Y->v-Y, 10-19 v-m, 4-9 v-l, 1-3 v-c, N/0 v-N, 'N/N' v-N, '3/2' takes best leg, 'Y/3' v-Y, 'ERR'/'NA'/'*x'/'*x/*x' -> v-NA.
- Tabs keyboard (arrow keys) and aria-selected wiring present; tab switch works after live updates.
