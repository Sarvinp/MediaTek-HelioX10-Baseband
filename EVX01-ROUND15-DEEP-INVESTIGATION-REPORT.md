# EVX01 — Round 15 Deep Investigation Report (2026-12-14)

**Mode:** read-only, offline, on the existing artifacts. The phone remained on r15,
SELinux untouched, no flash/reboot/NVRAM/network operation performed.
**Base:** commit `da2b7a9` + the corrected `EVX01-RF-NVRAM-CHECK-20261214.md`.
**Sub-reports:** ROUND15-A…G (this directory).

## 1. Executive summary

The mission consolidated the provenance, separated the three RF questions, audited
the build regression, re-scoped the original SIM problem, specified the calibration
reference, registered the hypothesis statuses, and produced the decision package.
**No new root cause was claimed; two retracted conclusions were formally closed and
the missing-evidence ranking now drives the next session.** The single most valuable
finding = the artifact inventory is complete: the v3 runtime has never been measured,
so every question that needs it is blocked at the evidence level, not the analysis
level.

## 2. Verified starting state (from commit da2b7a9)

As briefed: f15_ref = the r15 runtime; r16d_a = the r15 trace; no v3 dump; both
mode-0 tables populated; the registrations complete in both; EL52_001 recs 4–5 zero
on disk; the #17 assert tied to the zero-type record; the r15 walk unconfirmed; the
SIM DIAG silence incorrectly attributed to v3 in earlier rounds; no healthy
calibration reference.

## 3. New discoveries (vs da2b7a9)

- The canonical manifest with the per-artifact MD5s and the identity-anchoring
  evidence (A) — every observation now carries its build without relying on filenames.
- The three RF questions formally separated with the measured/reported/inferred/
  unavailable cells (B) — including that the v3 column is empty by inventory, not by
  assumption.
- The regression ledger with the syscomp and build-environment hypotheses
  effectively excluded, leaving the diagnostic-code/layout hypothesis (C).
- The SIM evidence status: the stock-era READY is the last success; the EF_IMSI-read
  divergence is the first failure; the receive-vs-driver question is formally
  undistinguished (D).
- The hypothesis register with 18 entries, 4 VERIFIED, 3 STRONGLY SUPPORTED,
  1 PLAUSIBLE, 3 RETRACTED, and the blocked/unmeasured set (F).

## 4. Artifact provenance matrix

See `ROUND15-A-PROVENANCE-AUDIT.md` (the manifest table + the superseded-findings
pointer table).

## 5. RF investigation conclusions

- **Q1 (the #17 assert):** VERIFIED — the walk into the zero-type record 4
  (`ephy_rf_error_check.c:85`, Data_Seq_Type, the saved r5).
- **Q2 (the calibration validity):** the stored inconsistency = STRONGLY SUPPORTED;
  the defect verdict = BLOCKED on the healthy reference.
- **Q3 (the boot-outcome difference):** the code is identical; the differing input
  is the runtime activation — the origin (the upstream caller gate) unresolved.

## 6. Build regression conclusions

The v3b/v4 pre-SIM crash correlates with the v3b-only diagnostic changes (the v3
booted; v4 = a clean config and still crashed; the build is reproducible; the syscomp
byte excluded). The mechanism (the linked layout vs the runtime side effect) is
unproven; the v3b-era map file is the missing prerequisite.

## 7. Original SIM investigation conclusions

The r15 build reaches the EF_IMSI read, does not accept the response, and re-selects
until the 521 assert. The stock fingerprint reaches READY on the same hardware/DB.
The divergence's byte-level cause is unresolvable from the existing artifacts; the
future validation needs the isolated lab + the dummy USIM.

## 8. Calibration reference requirements

See `ROUND15-E-REFERENCE-REQUIREMENTS.md` — the same model/RF variant
(1506V24P59)/schema/firmware/known-working/provenance/authorization/privacy; a
foreign variant's comparison is uninterpretable.

## 9. Contradictions and retracted findings

- "the mode-0 table zero in #15" — RETRACTED (the address was the #17's placement).
- "the chain never executed in #15" — RETRACTED (the table is built in both).
- "r16d_a = the #15 capture" — RETRACTED (the session ROM = r15).
- The v3-runtime attributions (the 86 CMDs/the 521/the DNL/the DIAG silence) —
  re-attributed to the r15 build.

## 10. Ranked remaining hypotheses

1. The v3b diagnostic changes break the boot via the layout (PLAUSIBLE — C/H9).
2. The calibration pair defect vs the template norm (BLOCKED on the reference).
3. The TOUT/controller-timing divergence as the SIM root (UNCONFIRMED — D/H15).
4. The RX-event activation difference between the builds (UNCONFIRMED — H11).

## 11. Missing evidence

The healthy reference pair; the walk-chain-entry witness; any v3-runtime artifact;
the v3b map; the SIM response metadata.

## 12. Recommended investigation priorities

Per G: the reference pair first (the zero risk), then the instrumentation
specification for the approval.

## 13. Decisions requiring user approval

The flash (any); the NVRAM/calibration actions (none proposed); the GitHub token.

## 14. Artifact and report inventory

- The reports: ROUND15-A/B/C/D/E/F/G + this file + EVX01-RF-NVRAM-CHECK-20261214.md.
- The artifacts: the 4 IMGs, the 2 full dumps, the 3 muxraws, the calibration pair
  (the MD5s in A).

## 15. Independent reviewer questions

See F (the register + the falsification conditions).

## The explicit closing answers

- **What do we know now that we did not know at da2b7a9?** The artifact inventory is
  formally closed: no v3-runtime artifact exists anywhere in the accessible set, so
  the v3 questions are inventory-blocked, not analysis-blocked. The regression
  hypotheses are now ranked with the syscomp/build-environment ones excluded.
- **Which previous conclusions have changed?** The four retractions above; the
  DNL/TX framing (the r15 build's TX stage, not the RX execution); the witness-type
  discipline applied across every table.
- **The last verified common state:** the bit-identical calibration pair + the
  populated mode-0 tables + the completed registrations + the identical assert-path
  logic across the builds.
- **The first directly observed difference:** the #17 walk frame (the selector 1,
  the range 2..5, the saved r5 at the rec4 type field) and its assert; no
  corresponding witness in the r15 artifacts.
- **Is the RF failure demonstrably related to the original SIM problem?** No. No
  evidence connects the RX/MIPI assert to the SIM null-byte storm; they share only
  the device and the build family. The SIM problem remains open on its own evidence.
- **The single most valuable missing observation:** the healthy same-variant
  calibration pair (decides the calibration defect) — closely followed by the
  walk-chain-entry witness on a non-#17 build.
- **Can the project advance further without modifying the device?** Only via the
  reference pair (a donor device) and by documentation. The device-side questions
  are exhausted offline.
- **What should the project owner authorize next?** (1) the donor-device calibration
  pull (the zero risk); (2) if a flash is acceptable, the walk-chain-entry
  instrumentation per the G specification, combined with the v3-instrument
  validation in one build.
