# EVX01 — W2 Candidate Build: BLOCKER REPORT (2026-12-14, offline only)

Authorized offline implementation from `97cecaf`. The original r15 image and the
rollback were NOT touched. Stopped at the blocker per the instruction
("if either path cannot be instrumented safely, stop and report the blocker").

## Part 1 — verified before the build attempt

- The r15 image: md5 `b7c813b3864513b2e486a139a5665e82`, 9,011,856 B (re-hashed).
- The IMG→payload mapping: img = 64-B header + payload + 236-B tail (the
  established envelope; the VA→payload identity for the ROM region).
- The 4,800-byte stack: the byte @img 0x6D04D1 = 0x12 (stored 0x12E0 → alloc 4,800)
  — re-verified in the image bytes this pass.
- The instrumentation targets checked against the exact r15 binary + the matching
  symbols (the r15 layout = the archived ELF — the literal discriminator).

## Part 2 — the site analysis (the real work done)

- The compiled file = `icc_switchControl_mtk_0.c` (the interface-0 driver — the
  active card's interface; mtk_1 = the sibling for interface 1).
- **The normal-completion site (source line 3346) = VA 0x10D900**, inside
  `SIM_CMD` (@0x10D870). Register state at the site (disassembled):
  `r4` = the outer struct ptr, `r2 = [r4+4]` = the inner struct, `r5` = the second
  struct ([r5+48]/[r5+47] = the state fields) — **the metadata fields (the
  lengths/status/error) are register-readable at this site; the trampoline design
  is feasible here.**
- **The error-exit site (source line 4069/4070): NOT LOCATABLE by the debug line
  map.** The decodedline table for mtk_0.c has NO entries for lines 4060–4072
  (the code = merged/optimized into the neighboring line regions); the only
  40xx entry = line 4073 → VA 0x10ED90 = the head of a DIFFERENT function
  (`L1sim_Cmd`), not the SIM_CMD error exit. The error-exit instruction therefore
  requires a manual disassembly hunt through the SIM_CMD tail region
  (0x10D9xx–0x10ED8x) against the source's is_err logic — a substantial further
  analysis that was not completable within this pass.

## Part 3 — the blocker

**BLOCKED: the error-exit path cannot be instrumented safely yet.**
The exact return instruction for the is_err exit is unidentified — patching an
unverified site risks corrupting the fault checks. Per the instruction, the build
stopped before authoring any patch bytes; **no candidate image was produced, and
the r15 image remains byte-identical (verified).**

## What a resumption needs

1. The manual disassembly hunt for the is_err exit in the SIM_CMD tail (the
   source's `SimCard->is_err = KAL_TRUE; *Error = KAL_TRUE; return 0;` sequence →
   its instruction pattern: the two stores + the return), cross-checked against
   the v3's source diff (the same file's line numbering).
2. The cave-space selection in the r15 image (the unowned 0xFF regions within the
   branch range of both sites).
3. The trampoline authoring (the register-preserving cave + the metadata reads +
   the print through the live channel) and the byte-exact diff verification.

The capture criteria (from the feasibility review) remain: the same boot phases,
the B0 87 → 521 → restart chain in the same attempt, and the DIAG line at the
exchange; a missing line beside the 521 = inconclusive unless independent evidence
establishes where the processing stopped.
