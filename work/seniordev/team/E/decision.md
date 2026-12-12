# Senior Dev decision (Team E), 8 Dec 2026

## Findings from code (A/B/AB generators + diffs; real v8 legs 1 and 4 are byte-identical to vB)
- vA c0Pre: `c0Pre = baseP.then(()=>cst(""))` starts once, at left<12 s, non-DRY, in the pre-release loop. It is reused only for attempt 0 (`at===0 && c0Pre ? c0Pre.then(r=>r||cst(""))`); null result or later attempts fall back to a fresh cst. cst is read-only (queryMyOrderNoComplete) and only supplies cm0 (modifyTime of an old orderCacheDTO) as a "stale vs new" marker; confirm is not changed. A reading taken 12 s early equals one taken 4 s early unless a second session creates an order in between (then the final cst(cm0) still catches it). No correctness bug found; syntax checks pass.
- But gain is about zero: in v15/vB, c0P is already started right after checkOrderInfo and runs IN PARALLEL with getQueueCount (~3-4 s). A1 only helps if one cst takes longer than the whole getQueueCount call. Not on the critical path today.
- A2 QC_BUSY_MS 400->200: max 2 retries on a read-only call, +0.2 s earlier on a busy reply only. No hammer risk (2 extra calls at most), gain <=0.4 s, only on busy.
- A3 diagnostics: try/catch, no network effect.
- vB patches (tail 45 s/500 ms, pre-poll 1 per 1.3 s from -20 s, pickHdr log): ran for real only once. Pre-poll goes through the same fire() path as warm polls, ~15 extra queryG before release; tail 500 ms x 2 inflight for 20 s extra is the only real rate-limit exposure and is the point of vB (ticket seen +27.7 s on 7 Dec).
- DRY data cannot separate A from B (differences inside server range 2.7-10 s). A1 path (non-DRY) never run. Testing vAB today and shipping vB (or the reverse) would waste both rounds.
- 12306 blocks a new order while an unpaid one exists and limits cancels per day, so rounds must not overlap.
- CK guard is per date+from+to: C88 (EUM->LHM) and C441 (LHM->EUM) do not collide.

## Decision
1. Version for today: vB, i.e. the existing test_*_22Dec_vB.js unchanged. It equals the real-day files, so what we learn is what we ship (first full-race run of pre-poll, tail, pickHdr, in non-DRY).
2. Rounds: C88 14:00 (first A+C then second D+F) and C441 15:15 (same). Skip C86 13:30.
   - C88 then C441 are 75 min apart (unpaid order expires ~30 min), the same order as real day 15 Dec; the user cancels/does not need to hold.
   - Both have the two-class fallback path (C86 is a first-only subset of that code, same file except TASK).
   - C86 13:30 would overlap C88 14:00; an unpaid C86 order would block C88 or burn a cancel.
   - C88 failed on 7 Dec at queue; C441 succeeded, so together they cover both outcomes.
   - Bonus: if C88 ends with no order (sold out, "没有足够的票"), no cancel is used and C441 still runs.
3. Real-day files (12, 15, 16 Dec): keep vB. Do not switch to vA/vAB: untested non-DRY path, near-zero gain.

## What today's result would change
| Result today | Action |
|---|---|
| Both rounds reach orderId or clean "no ticket", no new errors, pickHdr/tail logs sane | Keep vB for all real days. |
| Log shows preConfirm lap much later than getQueueCount lap (gap > ~300 ms, i.e. cst on the critical path) | Consider A1 only (not A2/A3) if gap > 1 s; A1 cannot be tested before 15 Dec, so below 1 s keep vB. |
| getQueueCount busy retries (qcRetry) seen and cost >= 0.4 s | Consider A2 alone (one-line change, low risk). |
| A bug or exception in vB tail/pre-poll (rate limit / captcha / 429 / "操作频繁" during pre-poll) | Revert to v15 polling values (tail 25 s/1000 ms, PRE_MS 0) for real days. |
| Ticket seen late (+20 s or more) and caught within 1 poll of appearance | vB tail confirmed; keep. |
| Server variance again 3-10 s for pick->getQueueCount | Nothing in A/B can fix it; keep vB. |

Final table
| Question | Answer |
|---|---|
| Version for today's 2 rounds | vB (test_*_22Dec_vB.js as is) |
| Rounds | C88 14:00 and C441 15:15; skip C86 |
| Real-day files | keep vB; change only on the table above |
