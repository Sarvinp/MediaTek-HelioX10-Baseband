# EVX01 — Final 48-Hour Report (from 9b651ea) — 2026-12-15

## Phase 1 — the actual project (verified)

| Item | Verified value |
|---|---|
| Report/artifact repo | the `campaign-results` branch, HEAD `9b651ea` (the local mirror /tmp/wt-master; the GitHub push = still PENDING, no token stored — by law) |
| The EVX01 source tree | `/root/moly-build-evx01-20261203` (server-local, **no VCS** — the GitHub repo = the campaign's REPORTS/artifacts, not the proprietary MOLY source; they are NOT equivalent and were never conflated) |
| The source revision | the Dec-3 build (`MOLY_LR9_W1423_MD_LWTG_MP_EVX01_2026_12_03_17_18`); its linked ELF sha256 = `5e73f29d…` = **the deployed-matching ELF** (byte-verified vs r15 for the 22 named functions) |
| Compiler / linker | arm-none-eabi GCC 4.6.2 (20121016) + GNU ld 2.21.1 (the tree's toolchain) |
| Build config | `LCSH6795_LWT_L` / LWG; `make.ini` + the `.orig-290`/`.orig-309` config backups; the full linker map present |
| Custom functionality (required) | the EVFIX Band-1 MIPI/EVENT-table family + the custom SIM helper set (`custom_imsi_thunk.c` R73/R124/R128 + the `custom_sim_driver.c` resolver hook) — the acceptance = the modem boots past ephy (the sweep nops), SIM READY, registration, service, zero fatals |
| Missing dependencies | none blocking the offline work; the tree's revision trail = the `.orig-316`/`.r81bak` backups (the thunk) + the make.ini backups |

## 2 — The confirmed defect

**The unbounded re-entry in `htc_imsi_try_fill`:** the work block
(custom_imsi_thunk.c:176–238 — the allocation at 178, `sim_get_ps_info` at 219)
executes OUTSIDE the `if(!r236_fired)` one-shot gate (153–175); the resolver
(`sim_get_logicalNum_from_app`, custom_sim_driver.c:219–225) hooks the helper on
EVERY L1sim command ⇒ with the flag set and the IMSI not yet valid, each
command-path pass re-enters the block — 656 B of frames per cycle.

## 3 — The supporting evidence (three independent layers)

1. **The pinned crash-dump verifier:** 81/81 predicted saved-return slots, 6
   complete 656-B cycles (3,936 of 4,800 B = 82%), `r236_fired = 1`, the fatal
   PC = PMCE_Allocate_Partition (the next cycle's allocation) — the recorded
   521 signature. Re-run locally with a documented readelf shim; all pins held.
2. **The source structure:** read from the two sha-pinned files (56c1920d /
   3535f554) — the gate/block split verified line-by-line; the resolver hook
   verified.
3. **The ELF-decoded real contracts:** refcounted int-local-para buffers
   (`free_int_local_para` @0x37D6E1: the count byte, decrement, the pool
   release at 0, the double-free = fatal 0x433); `l4c_smu_read_sim_req` =
   fire-and-forget with the file index as the callback identity; **no
   cancellation API exists** (the releases = a completion or a reset); the
   helper's buffer = a dead allocation (never sent, never freed — a leak per
   block, binary-confirmed).

## 4 — Remaining uncertainties

The cnf's identity-field attribution (msg+8) and the post-reset queue-flush
semantics are unverified; the shared-cache-vs-per-slot requirement
(iccSlotNum=2) is an owner decision; the compiled behavior of every proposed
line is untested; the dump-to-trace attribution remains session-level.

## 5 — The proposed engineering correction (source-level, reviewed)

At the state owner: the per-entry card-present check; `r236_busy` (the sync
nesting guard) + `r236_req_outstanding` (the async duplicate guard, released
by the generation-matched completion or the reset); `free_int_local_para(m,
mod, line)` balancing the buffer. The ctx gate, r236_fired, my_imsi_valid, the
R112 fatal-reporting markers, the error contract, both slot mappings, and all
retry semantics preserved.

## 6 — Tests performed and actual results

- Five harness generations (V1→V5), each independently reviewed; the final
  `host_reentry_test_v5.py`: **all assertions PASS** — the stale-completion
  rejection (the file-index identity), the per-entry card gating, the
  terminal-failure retry, the lost-read no-cancel contract (deferred to the
  reset), refcount-balanced accounting with the metrics persisting across
  resets; the baseline = unbounded recursion without any RX corruption.
- The independent audits reproduced: 17/17 (V3), 6/6 (the lifecycle review),
  the 5 expected V3 mismatches, and the 3 V4 contract gaps — every one fixed.

## 7 — Build and packaging feasibility

- **A. The existing EVX01 pipeline: EXISTS and works** (it produced the
  v3/v3b/v4 diagnostic images; the toolchain/config/map are complete) — but a
  fresh relink is BLOCKED by the active no-relink rule, and a naive relink
  re-exposes the ephy assert (the fresh-link class). The exact authorization
  required: **lift no-relink for ONE full source build carrying the sweep's
  ephy nop law + the re-entry correction (one variable)**.
- **B. A vendor-supported custom config: not available** (no vendor access).
- **C. A stock-derived custom base: feasible in principle** (the proven
  img-byte technique on the READY carrier) — **BLOCKED on the owner's
  enumerated required-changes list**.

## 8–9 — Candidate IMG / SIM READY / registration

**No candidate image exists** (no authorized build ran) ⇒ SIM READY and
registration = NOT TESTED on any corrected build. (The historical record:
READY only on stock #13.)

## 10 — The exact remaining blocker

**The packaging authorization:** under the active no-relink/no-cave rules
there is no route from the validated source correction to a deployable image
(the r15 lineage has no reserved executable space — the linker map is fully
allocated). Secondary: the required-changes enumeration for the stock-derived
route.

## 11 — The next decision required from the owner

Choose ONE: (a) authorize the single source-build validation (relink + the
ephy nops + the re-entry fix — one variable, with the verified r15 rollback);
(b) provide the required-changes list for the stock-derived minimal delta; or
(c) accept the source-level closure (the defect + the correction design + the
host evidence delivered) and separately decide the stock service recovery
(the inputs are staged and verified).

## 12 — Estimated time to delivery

With (a) authorized: the build + the pack + the offline verification ≈ 3–5
hours, then the device acceptance (the ~8-minute stock-matched window + the
service check) under its own approval — a validated release is achievable
within the remaining deadline. With (b): the delta authoring ≈ 2–4 hours
after the list arrives. Without either: the release stays closed at this
boundary.

## Final classification

**PARTIAL PROGRESS** — the defect is confirmed with a three-layer evidence
chain; the correction is validated in the host model with five rounds of
independent review; the real interface contracts are decoded; no deployable
candidate exists and the device gates (READY / registration / service /
stability) remain untested. The rollback (r15, `ee3a6fc0…`) is verified and
untouched; the phone is stable on r15.

No firmware modification, relink, flash, reboot, calibration change,
subscriber-data access, or remote push was performed in this pass.
