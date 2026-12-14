# ROUND15-C — Build Regression Review (2026-12-14)

## Chronological change ledger

| # | Build | Change class | Change | Outcome | Evidence | Uncertainty |
|---|---|---|---|---|---|---|
| 1 | r15 (flash #12) | Diagnostic logging | none relative to the campaign base (the stable flood-state build) | boots 4/3/3; SIM NOT_READY; the null storm; the 521 asserts | verified (the multiple dumps) | — |
| 2 | r15 | Build config (the img byte) | the stack stored 0x12E0 @payload 0x6D0491 (the mtk_rel region — the binary patch, not the config) | alloc 4,800 | verified (the round-11/13) | — |
| 3 | v3 (flash #15) | Diagnostic logging | + the SIM_DIAG_DUMP at the 4 return sites in SIM_CMD + the saw_tout/saw_rxtide globals (the uncovered returns @3301/@4069 remain) | boots 4/2/2→4/2/3; the SIM phase ran (86 CMDs in the r16d_a-era session — **re-attributed: the r15 build**; the v3's own runtime = unmeasured) | the session provenance was corrected (the round 14) | the v3 runtime behavior = unmeasured |
| 4 | v3 | Memory layout | the fresh-link placements: the code +~0xB8–0xC8, **.bss +0x180** (the SetCustomData literal 0xF31A1264) | — | verified (the signature + the literals) | — |
| 5 | v3b (flash #16) | Diagnostic logging | + the DIAG at the @4069 exit + `sim_last_int_g` (the global + the HISR store) + the `lint=` field | **pre-SIM crash loop (~17 s/session)** | verified (the sessions + the phases) | the causal mechanism unproven |
| 6 | v4 (flash #17) | Build config | the syscomp corruption removed (the clean 4,048-trial config); otherwise = v3b | the same pre-SIM crash loop | verified | the same |
| 7 | (the r15 restore) | — | the return to the known-stable r15 | 4/3/3 | verified | — |

## The key observation

v3 and v3b differ ONLY in the diagnostic-code additions (the round-5 ledger #3 vs #5);
v4 = v3b with a clean config. v3 booted past the RF stage into the SIM phase; v3b/v4
did not. **The pre-SIM crash correlates with the v3b-only diagnostic changes** — but
temporal correlation is not causation, and the mechanism is unproven:

- The diagnostic additions shift the linked layout (the .bss moved +0x180 in v3b/v4
  vs v3's ELF-VA placement — measured). A layout-dependent failure remains possible.
- The diagnostic additions also execute at runtime (the HISR store); a runtime side
  effect is possible but no evidence supports it (the crash = pre-SIM, before any
  DIAG emission).

## Ranked regression hypotheses

1. **The v3b diagnostic additions break the boot via the linked-layout change**
   — supporting: the v3 booted / the v3b+v4 did not; the .bss shift measured;
   the syscomp exclusion (the v4 clean = still crashed). Contradicting: no direct
   causal chain identified. Missing: the v3b map file (not retained) to name what
   moved where.
2. **A runtime side effect of the new HISR store** — supporting: the change is in the
   interrupt path. Contradicting: the crash occurs before any SIM interrupt activity
   is observed. Missing: the earliest-crash dump with the full region coverage.
3. **The build-environment nondeterminism** — supporting: none. Contradicting: v3b
   and v4 (the independent links) produce the identical non-ELF placement, i.e. the
   build is reproducible. Status: effectively excluded for the reproducible parts.
4. **An unrelated source change** — none exist (the source diff = the diagnostics
   only; the final diff = 4,320 B reviewed).

## Prerequisites to close

The v3b-era map file (or a relink reproducing the layout with the map), and one full
EE dump of the v3b/v4 boot with the complete region coverage (the #17-era partials
cover the EXTSRAM but the earliest-crash state is not sampled).
