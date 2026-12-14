# EVX01 — Delivery-Decision Report (from ca1021b) — 2026-12-15

Read-only assessment; no build, relink, flash, or device work. All evidence
from the verified tree, the pinned artifacts, and the V1→V5 record.

## Phase 1 — release prerequisites (the provenance manifest)

| Item | Verified value |
|---|---|
| Source tree | `/root/moly-build-evx01-20261203` (server-local, no VCS — the revision trail = the `.orig-246…316`/`.r81bak` file backups) |
| Build command | `make LCSH6795_LWT_L(LWG).mak new` — the standard MOLY flow; **BUILD END 2026/12/03 17:20:55, VERNO=MOLY.LR9.W1423.MD.LWTG.MP.EVX01** |
| Toolchain | GCC 4.6.2 (md5 `b9e4587abb0b069e`) + ld 2.21.1, in-tree |
| Build scripts | make.sh, compile_verno.sh, verify_r211j.py, make_stub_libs.sh, check_missing.sh — present |
| Linked ELF | sha256 `5e73f29d…` = the deployed-matching build (22 functions byte-verified vs r15) |
| Reproducibility | the v3/v3b/v4 diagnostic builds prove the pipeline works; a rebuild of the SAME tree state = expected to reproduce the ELF byte-for-byte (not re-proven this pass) |
| Checks preservation | a source build preserves every check by construction (no check-suppressing edits in the required-custom set); the integrity/signature chain = the htcfix boot bypass (already part of the deployment) |
| Missing vendor components | none identified for the build itself; **the ephy nop law is NOT source-side** — it exists only as the r15 img-byte sweep ⇒ a fresh build MUST re-apply it (as img bytes post-build, or as a source port) |
| Required-custom vs experimental | REQUIRED = the EVFIX family + the SIM helper set + the boot bypass; EXPERIMENTAL (not required for the release) = the r-series img patches (the stack sizes 3,008/4,032/4,800, the r11 reporter-nop) — none is in the source tree, and none fixed 521 |

## Phase 2 — the consolidated uncertainty classification

| Item | Class |
|---|---|
| The re-entry defect; the block-outside-the-gate structure; the resolver hook | **VERIFIED (source + dump)** |
| Refcounted buffers; free_int_local_para; the fire-and-forget l4c; no cancellation API; the dead m allocation | **VERIFIED (ELF disasm)** |
| The callback identity = the file index; the cnf field at msg+8 | **INFERRED (strong, unconfirmed layout)** |
| Post-reset queue flush; stale-callback survivability | **ASSUMPTION** |
| Shared-cache serving both slots = the intended requirement | **ASSUMPTION (owner question)** |
| The compiled behavior of the correction's lines | **UNTESTED** |
| SIM-task serialization of all callers | **SUPPORTED (one dump chain) — not exclusive proof** |

## Phase 3 — the release feasibility matrix

| | A. supported EVX01 source build | B. stock-derived custom | C. temporary stock service |
|---|---|---|---|
| Required inputs | the tree ✓, toolchain ✓, make flow ✓, the ephy nop law (port), the re-entry fix (source), ONE relink authorization | the stock img ✓ (verified), the required-changes list (**MISSING — owner**), the delta technique ✓ | the stock img ✓ + the DB (already on device) ✓ |
| Technical risks | the fresh-link ephy class (mitigated by the nops); new-code regressions; the fix's runtime untested | unknown interactions of the custom delta on the stock base; the acceptance of a stock base as "custom" | none (the #13-proven route) |
| Owner authorization | lift no-relink for ONE build (the exact smallest authorization) | the required-changes enumeration + the stock-base acceptance | a simple "go" (already staged) |
| Engineering time | ~3–5 h (build + pack + the nop re-application + the offline verification) | ~2–4 h after the list | ~30 min |
| Validation time | the ~8-min stock-matched window + the service check (separate device approval) | same | same |
| Satisfies the custom-IMG requirement | **YES (a true custom build)** | YES (if the stock base is accepted) | **NO (service only — a separate decision)** |

## Phase 4 — the frozen acceptance criteria

As specified: the mandatory custom functionality; normal init; SIM READY;
registration; one approved service check; no fatal 521; no ePHY fatal; no
restart through the matched stock window (~8 minutes, start/end events to be
confirmed at run time); all security/integrity checks operational; the
verified rollback (`ee3a6fc0…`) available. Nothing suppressed, nothing
combined: the candidate = ONE change set (the ephy nops + the re-entry fix,
both required for a bootable SIM-reaching custom image — documented as two
named components of the single delivery, not hidden as one variable).

## Phase 5 — the decision-ready answers

1. **Feasible?** YES — technically feasible via route A (the pipeline exists
   and works); the compliance condition = the checks preserved by
   construction + the rollback verified.
2. **Missing dependencies:** (i) the ONE-build relink authorization; (ii) the
   ephy nop law's port (a build step, not a dependency); for route B: the
   required-changes list.
3. **Direct evidence:** the pinned hashes; the 81/81 frame verification; the
   ELF-decoded contracts; the V5 assertion suite; the five review rounds.
4. **Remaining assumptions:** per the Phase-2 table (the cnf identity field,
   the queue flush, the slot requirement, the compiled behavior).
5. **Within the remaining deadline:** route A's build + the offline
   verification (3–5 h) + the device acceptance under its own approval;
   route C's recovery (30 min, staged).
6. **The smallest separate authorization:** **lift the no-relink restriction
   for exactly ONE source build of the existing tree + the two named
   components** (with the verified r15 rollback standing).
7. **The recommended delivery route:** **A** (the supported source build) —
   it is the only route that produces a true custom image with all checks
   preserved; **C** runs in parallel as the service fallback if permitted.
8. **The contingency if the custom build cannot pass:** restore/keep the
   stock pairing for service (route C — the #13-proven configuration), keep
   the r15 research state archived, and the defect/correction record stands
   as the deliverable.

## Recommendation: **GO for the next engineering decision** — authorize
route A's single build (or provide route B's list). NO-GO on any device
operation until the candidate is built and verified offline under that
authorization.

Classification: **PARTIAL PROGRESS** — the defect chain closed, the correction
validated in the host model, the build path identified and feasible; the
candidate does not yet exist.
