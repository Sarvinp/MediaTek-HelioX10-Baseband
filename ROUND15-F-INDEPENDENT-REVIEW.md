# ROUND15-F — Independent Review: Hypothesis Register (2026-12-14)

Statuses: VERIFIED / STRONGLY SUPPORTED / PLAUSIBLE / UNCONFIRMED / CONTRADICTED /
RETRACTED / BLOCKED / UNMEASURED.

| # | Hypothesis/conclusion | Strongest supporting evidence | Strongest contradicting evidence | Status |
|---|---|---|---|---|
| H1 | The #17 assert = the walk into the zero-type record 4 (`Data_Seq_Type`, ephy_rf_error_check.c:85) | the assert frame + the saved r5 → the rec4 type field + the identical code logic | none direct | **VERIFIED** (for #17) |
| H2 | EL52_001 records 4–5 = zero in the stored file | the byte-exact RAM match + the disk read | none | **VERIFIED** |
| H3 | The event demands range 2..5 | the EL31_000 entry decode (the u16 group 2,2,5,1,0x208) | the field semantics = inferred from the structure, not documented | **STRONGLY SUPPORTED** |
| H4 | The pair is internally inconsistent as stored | the demand vs the supply mismatch | the sibling files share the same shape (the possible template norm) | **STRONGLY SUPPORTED** (the inconsistency) / the defect-judgment BLOCKED (the reference) |
| H5 | The assert-path code logic = identical in all four builds | the aligned mnemonics (r15/v3/v3b/v4) | none for the analyzed functions | **VERIFIED** (for the analyzed functions) |
| H6 | The .bss placement: r15/ELF = the base; v3/v3b/v4 = +0x180 | the literals @+0xFC/+0x268 (the measured) | the round-11 ELF-VA read of the f15 = was the r15 build, now correctly attributed | **VERIFIED** |
| H7 | f15_ref = the r15 runtime reference | the ROM match (7,669,528 B) + the literal 0xF31A10E4 | none | **VERIFIED** |
| H8 | r16d_a = the r15-build trace | the session ROM (221938.bin) + one session = one build | no in-trace build marker | **STRONGLY SUPPORTED** |
| H9 | The #16/#17 pre-SIM crashes = the v3b-only diagnostic changes | the v3 booted / the v3b+v4 did not; the v4 = the clean config | the mechanism unproven; the .bss shift = the alternative vector | **PLAUSIBLE** |
| H10 | The v3 build's runtime state | no dump/trace exists | — | **UNMEASURED** |
| H11 | The r15 build's RX-event walk | no execution-moment artifact | — | **UNCONFIRMED** |
| H12 | "The mode-0 table zero in #15" (the round 8) | — | the corrected mapping: the r15's own table @0xF31DFFEC = populated | **RETRACTED** |
| H13 | "The chain never executed in #15" | — | the table built in both (the round 14) | **RETRACTED** (superseded by H11's narrower framing) |
| H14 | "r16d_a = the #15 capture" | — | the session ROM = the r15 | **RETRACTED** |
| H15 | The TOUT non-firing = the controller-timing divergence | the trace absence documented | no timing measurement exists | **UNCONFIRMED** |
| H16 | The calibration validity verdict | — | the healthy reference = unavailable | **BLOCKED** |
| H17 | The v3 DIAG silence (the runtime) | — | no v3 trace exists | **UNMEASURED** |
| H18 | The dump machinery contaminates the KSATSIM watermark | the r15 inner-frame analysis | never confirmed | **UNCONFIRMED** |

## The reviewer questions answered (per the major conclusions)

- **H1:** the falsifying evidence = a #17 dump with the correct base showing a
  populated rec4 type — the current read = double-checked with the +0x130 mapping.
- **H5:** falsified by any mnemonic difference — none found across the three
  independent alignments.
- **H9:** falsified if a v3b-era map file shows no load-bearing layout move, or if
  the crash reproduces with the v3b source minus the diagnostic additions — both =
  the future-flash work (the approval required).
- **The alternative explanations considered for H9:** the build environment
  (excluded — the reproducible placements), the syscomp (excluded — the v4 clean
  config also crashed), the RF data (excluded for the crash — the config identical
  to the booted builds).
