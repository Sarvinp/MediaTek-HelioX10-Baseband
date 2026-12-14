# EVX01 — Consolidated Engineering Review (V5, real contracts) — 2026-12-15

From `77dbd12`. The independent audit reproduced: **the V4 assertions PASS + the
3 contract-sensitive gaps** (`evx01_v4_audit.py`, strict mode). This pass moved
from simulation to the ACTUAL interface contracts via the archived ELF's
disassembly — the six priorities answered below.

## Confirmed findings (binary/source evidence)

1. **The allocation ownership contract — CONFIRMED.**
   `free_int_local_para(buf, mod, line)` @0x37D6E1: the int-local-para buffers
   are **refcounted** (the first byte = the count; free decrements; the pool
   release at zero; **freeing an already-zero count = `kal_fatal_error_handler_int(0x433, 2)`** — a built-in double-free guard). The ownership = caller-owned
   until sent or freed. `l4c_smu_read_sim_req` @0x392838 constructs and sends
   its OWN message para — **the helper's m buffer (line 178) is never sent:
   the dead allocation is binary-confirmed; the balanced release =
   `free_int_local_para(m, mod, line)` by the same task.**
2. **The callback identity — the natural contract = the FILE INDEX.** The
   request's `r1` (the usim_ef_info index, 15) is carried at [para+4] of the
   submission and returns in the read_cnf (the capture already reads it as
   `fi` at msg+8). A completion whose file index ≠ the current request's =
   stale/unrelated → reject (v5 models this; the capture-side check = the
   one-line change). LIMIT: the file index is a WEAK identity — an old
   completion for the same file (a repeat request after a confirmed loss)
   remains indistinguishable without a stronger token (the generation).
3. **Terminal failure semantics — PARTIAL.** A negative/mismatched completion
   is observable (the capture's scan fails to match) and can release the
   request; a MISSING completion (a lost read) is NOT distinguishable from a
   slow one by the callback alone.
4. **Cancellation — DOES NOT EXIST in the actual interface.** The submission
   is fire-and-forget; no cancellation API is called or offered to the helper.
   The ONLY releases for an outstanding read = a completion or a modem
   restart. The v4 'timeout_confirmed' was a modeled facility, not a real
   one — recorded as such in v5. **Consequence: a genuinely lost read leaves
   the outstanding-request guard set until the next reset (the retry is
   deferred, not corrupted).**
5. **Reset lifetime / removal ordering.** The reset clears all BSS statics
   (guards, flags, refcounted-buffer accounting state is in the pool, not the
   helper); the v5 reset preserves only the measurement counters (fixing the
   audit's item 5). Removal without a reset: the per-entry card check blocks
   new work; a stale success for the removed context is rejected by the
   file-index/identity rule only if it carries a distinguishable index —
   otherwise it can mark the shared cache valid (a disclosed gap).
6. **Context isolation.** The one SIM task serializes all work (the dump
   chain); the helper state is slot-shared BY DESIGN (the single IMSI cache;
   iccSlotNum=2, the PHONE2 entry believed unused). Per-slot independent
   requests = a REQUIREMENT question for the owner, not an engineering fix.

## The v5 host results (host_reentry_test_v5.py — all assertions PASS)

The file-index identity rejects stale completions (wrong index → the current
request stays pending); the terminal-failure retry lands; the lost-read
contract (no cancel) defers until the reset; the refcount-balanced free gives
acq==rel with the metrics persisting across resets. **No production claim:
this is a Python model of the pinned source's control flow plus the decoded
contracts; the firmware behavior of the proposed lines remains untested.**

## Unresolved assumptions

- The read_cnf's file-index field attribution (msg+8 = the request's index)
  is derived from the capture's own read + the submission's [para+4]; the
  full cnf struct layout is not independently documented.
- Whether the platform can deliver an old completion after a reset (the
  message-queue flush semantics) — unverified.
- The shared-cache-vs-per-slot requirement — the owner's decision.
- The compiled behavior of every proposed line (the capture-side index
  check, the free call, the guards) — untested on any build.

## The exact release blocker (consolidated)

**No verified packaging route exists for any correction on the r15 lineage**
(no reserved executable section in the linker map; no-relink/no-cave in
force), and no compiled correction or device validation is available. The
release gates (mandatory custom behavior, SIM READY, registration, the
approved service check, zero restarts over the matched stock window) are all
open.

## Delivery recommendation

**PARTIAL PROGRESS — HOLD the custom release.** Deliver: the confirmed
re-entry defect, the decoded contracts (refcounted buffers + the free API +
the fire-and-forget submission + the file-index identity), the corrected C
fragment (the guards + the per-entry card check + the capture-side index
check + the balanced free), and the v5 host evidence. The decisions for the
owners: (1) the firmware owner — confirm the cnf identity field and the
queue-flush semantics; (2) the platform owner — the shared-vs-per-slot
requirement; (3) the release owner — authorize the source-build validation
path (a fresh relink + the sweep's ephy nop law, one variable, separate
approval) or accept the source-level closure for this deadline.
