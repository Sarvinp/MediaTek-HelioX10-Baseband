# EVX01 — W2 Upstream Field Trace: Final Report (2026-12-14, from 29939c2)

Offline, metadata-only, from the provided resolved map. The r15 image and rollback
untouched; no patch bytes authored; no device work.

## Phase 1 — evidence pinned

- r15 IMG: md5 `b7c813b3…` (re-hashed) ✓; the archived ELF sha256 prefix
  `5e73f29dc44d3b04` ✓ = the provided hash ✓.
- IMG↔ELF byte identity at the sites verified: IMG bytes @0x10DD1E = `63 68 b3 f8`
  = `ldr r3,[r4,#4]` (0x6863) + `ldrh.w r2,[r3,#124]` ✓ — the payload mapping and
  the ELF symbols are usable.

## Phase 2 — the field trace (the decisive discovery)

**The late error path (0x10DD1E → the common return 0x10DDE2) ALREADY CONTAINS a
metadata print series in the stock/r15 binary:** consecutive `DRV_ICC_print`
calls (class r0=4) reading, at the error exit:
- `[SimCardCtrl+124]/[+128]` (two u16s, combined into one u32 for the print) —
  the exchange's latched length/state pair;
- `[param+2]/[+3]/[+4]` (the cmd/param struct's response bytes — the SW-class
  bytes as latched for this exchange);
- `[SimCardCtrl+0/4/8/16/32]` (a u16 counter array — the error/timing counters,
  including the TOUT/BRR-class counts);
- `[SimCardCtrl+36/52/96/104]` + `[r5+43]` (further state/timing fields);
- the timestamp via `drv_get_current_time` @0x10DD30.
- The common return `mov r0,r8` — **the function's return value IS r8 (the
  param struct pointer), and an error return of 0 is a distinct function result.**

The normal path's fields flow through the same ctrl struct; the 0x10D900 site
(controller setup) precedes completion, and its register state (r4/r2/r5) makes a
trampoline feasible there — but **no new instrumentation is needed to read the
error path's state: the stock code already prints it.**

## Phase 3 — the observation-point comparison (in the required order)

1. **Existing diagnostics (WINS for the late error path):** the DRV_ICC_print
   series @0x10DD30–0x10DDB0 records the latched response bytes, the length-class
   pair, and the error/timing counters at the error exit — provided the runtime
   debug level admits class-4 prints (the same channel that emits the observed
   CMD-header prints).
2. An upstream attributable point: exists (the ctrl struct is stable through the
   exchange) but is unnecessary given (1).
3. A minimal new r15 point (the trampoline at 0x10D900): needed ONLY for the
   normal-completion fields (the attributable expected/actual pair at the
   RX-complete return), which the error-path series does not cover.

## The outcome classification (kept distinct)

1. Early rejection: distinguishable by the absence of the completion-era prints.
2. Normal completion with attributable count/status: requires (3) or an existing
   print in the normal tail — NOT established by this pass.
3. **Late driver error: FULLY attributable via the existing print series — each
   field is read at the exit, after the latches, before cleanup.**
4. Fatal/reset with no completion record: the 521-at-allocation case — the
   interrupt kills the task BETWEEN commands; the absence of the error-path
   prints + the fatal position = the "interrupted" signature (inconclusive for
   the receive result per the rule).

## Verdict: **PARTIAL W2 SUPPORTED — the error path via the EXISTING diagnostic; no candidate needed for it**

- The authorized offline candidate is NOT built: the required first-option
  observation point (the existing prints) covers the late error path, and the
  normal-completion trampoline would be a SECOND instrument for a narrower
  question — a design change worth its own review given the print series exists.
- **The remaining runtime checks (future capture):** (i) whether class-4
  DRV_ICC prints are emitted in the r15's live debug level (the CMD-header
  prints prove the channel is live; the class gate is the open question);
  (ii) the attempt attribution — the print series' timestamp + the CMD-header
  stream + the fatal markers associate the record with the same B0 87 attempt;
  (iii) a usable B0 87 record attributable to the same attempt as the fatal 521
  and the modem restart = the capture success criterion.
- **The precise open items for the normal path:** the expected/actual length
  attribution at the RX-complete return (the producer = the controller residual
  count; its consumption on the normal path is not yet traced through the
  HISR/RX chain) — that is the remaining W2 gap if the error-path prints prove
  sufficient at runtime.

No wire-content or 521-origin conclusions are drawn. Phone on r15; nothing
flashed, pushed, or modified.
