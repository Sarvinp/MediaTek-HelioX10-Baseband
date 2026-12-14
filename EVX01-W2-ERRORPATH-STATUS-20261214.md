# EVX01 — W2 Error-Path Blocker: Status After the Directed Hunt (2026-12-14)

Resume of `1413b70` under the offline-only authorization. The original r15 image
and rollback remain untouched; no patch bytes were authored.

## The corrected function map (this pass)

- `SIM_CMD` = VA **0x10D870 … 0x10E937** (≈4,295 B; the next function
  `SIM_HISR_Multiple` begins @0x10E938 — the earlier 0x10ED90 assumption was a
  different function's head).
- The normal-completion site (source line 3346) = **0x10D900** (verified last
  pass; the register state = r4/r2=[r4+4]/r5 struct pointers — the trampoline is
  feasible there).
- The error exit (source line 4069) lies inside 0x10D870–0x10E937; the decodedline
  map has NO entry for it (merged/optimized), and the v3 source diff does NOT
  touch the is_err block (confirming v3's non-coverage — no cross-check anchor
  exists there).

## The hunt performed

- The SIM_CMD tail beyond 0x10E937 was disassembled and found to belong to
  `SIM_HISR_Multiple` — excluded from the hunt.
- Within SIM_CMD's true extent, the is_err pattern
  (`SimCard->is_err = 1; *Error = 1; return 0;` → a struct-byte store of 1 + a
  pointer store of 1 + `movs r0,#0` + the epilogue) was NOT yet located: the
  pass's disassembly windows did not reach a matching sequence, and the
  remaining extent (≈0x10D9xx–0x10E937, ~4 KB of Thumb code) requires a
  systematic pattern scan that did not fit this pass.

## The state of the two paths

| Path | Status |
|---|---|
| Normal completion (0x10D900) | **site verified, register state analyzed — instrumentable** |
| Error exit (is_err) | **site NOT identified — the exact unresolved item** |

## Outcome: the blocker REMAINS; no candidate built

Per the authorization's stop rule, the build stops before any patch. The exact
unresolved item: **the compiled instruction sequence of the is_err error exit
inside 0x10D870–0x10E937** (its address, its register state, and whether the
compiler merged it with other exits such that the metadata is still valid at the
merge point).

The resumption path (unchanged from the blocker report, now with the corrected
function extent): a systematic scan of 0x10D870–0x10E937 for the
store-1/store-1/return-0 pattern (a scripted capstone/objdump pass), then the
merge-point analysis, the cave selection, and the trampoline authoring — all
offline, all against the verified r15 binary.
