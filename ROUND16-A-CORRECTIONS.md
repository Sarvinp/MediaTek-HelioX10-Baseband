# ROUND16-A — Corrections to Round 15 (2026-12-14)

All Round 15 reports are preserved as historical records; the corrections below
supersede the specific statements cited. No earlier file was edited.

## A1. The +0x180 placement cannot explain the v3 vs v3b difference

**Measured facts:** the SetCustomData literal = 0xF31A1264 and the mode-0 table =
0xF31E016C in **v3, v3b and v4 alike**; r15 alone carries 0xF31A10E4/0xF31DFFEC.
**Correction:** the +0x180 .bss shift is a property of ALL fresh-link diagnostic
builds, including the one that booted (v3). It therefore **cannot, by itself,
explain the v3-vs-v3b behavior difference**. ROUND15-C's hypothesis #1 is reframed:
the candidate cause is *whatever else* changed between the v3 and v3b links (the
additional diagnostic code and any secondary layout effects it produced), NOT the
shared +0x180 shift. **Other layout differences are not excluded** — only the
shared one is exculpated.

## A2. The v3 DIAG runtime behavior = UNMEASURED

ROUND15-D stated the DIAG instrument "never emitted". **Correction:** no verified
v3 runtime trace exists; the correct statement is **"the v3 DIAG runtime behavior =
UNMEASURED"**. The source-level observation (two uncovered return paths in SIM_CMD)
stands as a static explanation of a hypothetical silence, not as an observed one.

## A3. The L1DMA channel-table counts must not be re-linked to the SIM storm

ROUND15-D cited the 2,497/2,216 [EXC] counts in connection with the null-byte storm.
**Correction:** `EVX01-TRACE-ALIGN-20261214.md` retracted that interpretation — the
[EXC][L1DMA] lines are the early-boot channel-table dump (constant stop pointers,
repeated per crash cycle) and have no demonstrated relation to SIM exchange
corruption. The storm's own evidence = the exchange-level divergence (the
re-selection after `b0 87 00 09`) and the fatal 521, not the [EXC] counts.

## A4. Narrowed eliminations

- **Build environment:** the reproducible placements across two independent links
  (v3b, v4) show those addresses are deterministic. **They do not establish complete
  build-environment equivalence**; other environment contributions remain possible.
  ROUND15-C's "effectively excluded" is downgraded to "not supported by current
  evidence".
- **Configuration:** v4's clean-config failure shows the *specific* syscomp
  corruption was not the sole cause. **It does not exclude every configuration
  contribution** to the v3b/v4 crash.
- **The r15 walk:** the absence of an execution frame in the r15 dump **does not
  prove the path did not run** (a saved frame exists only inside a crash). The
  r15-side status remains UNCONFIRMED, never "not executed".

## A5. Hypothesis-register recount

Recounted from ROUND15-F directly: **VERIFIED = 5 (H1, H2, H5, H6, H7)**;
STRONGLY SUPPORTED = 3 (H3, H4, H8); PLAUSIBLE = 1 (H9); UNCONFIRMED = 3 (H11,
H15, H18); RETRACTED = 4 (H12, H13, H14, and the v3-DIAG-silence claim); BLOCKED
= 1 (H16); UNMEASURED = 2 (H10, H17). The Round 15 consolidated report's "4
VERIFIED" was a miscount — this file is the reconciled reference.

## A6. Boot outcome vs runtime evidence

The v3 "booted normally" claim rests on the session-derived phase reports
(`md1:4/2/2→4/2/3`) and the loop behavior — **reported outcomes**, not
independently reproduced runtime measurements. Wherever a Round 15 table cited the
v3 boot, it is a *reported* outcome; the v3 runtime internals = UNMEASURED.

## A7. Status table (the corrected project assessment)

| Topic | Corrected assessment |
|---|---|
| f15_ref identity | r15 runtime reference (verified) |
| The #17 RF assert direct cause | documented (the walk into the zero-type record) |
| The cause of the build-behavior difference | **unresolved** (the +0x180 shift exculpated) |
| Calibration defect | unproven (the reference pair missing) |
| The v3 runtime state | UNMEASURED |
| The SIM NOT_READY root cause | unresolved |
| RF assert ↔ SIM link | unproven |
| The TOUT hypothesis | unconfirmed |
| The layout hypothesis | requires the A1 reframing |
