# ROUND15-G — Decision Package (2026-12-14)

## Concludable without further device interaction

- The provenance map: every artifact's build identity, verified by the literal
  anchors and the ROM match (A).
- The #17 assert mechanism: the walk into the zero-type record 4, the source line
  and the register-level witness (B, F/H1).
- The stored-data inconsistency of the calibration pair (B, F/H4).
- The code-logic identity of the assert path across all four builds (B, F/H5).
- The build-regression ledger and the ranked hypotheses for the v3b/v4 pre-SIM
  crash (C).
- The SIM evidence status: the milestones, the attribution corrections, and the
  undistinguished receive-corruption vs driver-decision question (D).
- The reference-pair specification for the calibration validity judgment (E).

## Not concludable from the existing artifacts

- The v3 build's runtime behavior (no dump, no trace — UNMEASURED).
- Whether the r15 build activates the Band-1 RX event (no execution-moment artifact).
- The calibration validity verdict (no healthy reference).
- The causal mechanism of the v3b/v4 pre-SIM crash (the layout vs the diagnostic
  code, unresolved).
- The SIM divergent response's byte content (the metadata was never captured).

## The missing evidence, ranked by distinguishing power

1. **The healthy same-variant EL31_000/EL52_001 pair** — decides H4 (the calibration
   defect vs the template norm) with zero device risk.
2. **An execution-moment witness at the walk-chain entry on a non-#17 build** —
   decides H11 (the activation difference) and reframes Q3 (the boot-outcome
   difference). Requires either a full EE dump during an RX-active window or the
   chain-entry instrumentation.
3. **A v3-runtime dump or trace** — converts H10 (the unmeasured) into evidence and
   validates/rejects the v3 DIAG instrument's design.
4. **The v3b-era link map** — names what moved in the layout and sharpens H9.

## Activities requiring separate authorization (the user's return)

- Any flash (including the chain-entry instrumentation and any v3-rewrite).
- Any NVRAM/calibration modification (none proposed; the analysis is read-only).
- The GitHub push (the token).

## Activities requiring a controlled laboratory environment

- The protocol-level SIM validation with a synthetic/dummy USIM (the raw EF_IMSI
  payload logging is lawful only against the dummy card).
- Any timing measurement of the SIM clock/TOUT behavior on hardware.

## Directions to discontinue

- Further offline mining of the existing dumps for the #15/#17 difference: the
  artifacts are exhausted (the rounds 6–14); the residual questions are all
  witness-limited, not analysis-limited.
- The "mode-0 table state" as a discriminator (retracted — populated in both).
- Attributing any observation to the v3 build without a v3 artifact.

## The highest-priority next direction

**Obtain the healthy same-variant calibration pair (user action, zero risk), and in
parallel prepare — for the user's approval — the walk-chain-entry instrumentation
specification** so that one authorized flash yields both the r15-build's walk
witness and the v3-instrument validation. Until then, the project advances by
documentation quality, not by new evidence.
