# ROUND16-B — Evidence Quality Audit (2026-12-14)

## Classification of the major conclusions' supporting evidence

| Conclusion | Evidence class | Notes |
|---|---|---|
| f15_ref = the r15 runtime reference | **Direct observation, independently reproduced** (the ROM byte-match by the second AI + the SetCustomData literal by this agent) | the strongest identity chain in the project |
| The #17 assert mechanism (the walk → the zero-type rec4 → the assert) | **Direct observation** (the crash frame, the saved r5) + **reproduced measurement** (the code-path decode, the literals) | the strongest causal chain |
| EL52_001 recs 4–5 zero on disk | **Direct observation** (the file bytes + the RAM byte-match) | |
| The event range 2..5 | **Inference** from the record structure (the u16 group), consistent across two AIs' readings, but not documented semantics | |
| The assert-path code logic identical across the builds | **Reproduced measurement** (the aligned mnemonics, 3 independent alignments) — scoped to the analyzed functions only | |
| The .bss placements (r15 vs the fresh links) | **Direct observation** (the literal reads) | |
| r16d_a = the r15-build trace | **Inference** (the session's dump ROM + "one session = one build"); no in-trace build marker | |
| The v3 booted (4/2/2→4/2/3) | **Historical report** (the session phase logs) — not independently reproduced | |
| The v3b/v4 pre-SIM crash loop | **Historical report** + the session rotation evidence | |
| The mode-0 tables populated in both | **Direct observation** (each at its own verified address) | |
| The r15 RX-event execution | **Missing evidence** | |
| The calibration validity | **Missing evidence** (the reference) | |
| The SIM receive-vs-driver distinction | **Missing evidence** (the response metadata) | |

## Conclusions whose wording outran their evidence (corrected in Round 16)

- "The v3 DIAG instrument never emitted" → UNMEASURED (A2).
- "The chain never executed in r15" → UNCONFIRMED (A4).
- "The build environment effectively excluded" → not supported by current evidence (A4).
- The [EXC] counts as storm evidence → retracted linkage (A3).

## Artifact-manifest audit (the gaps in ROUND15-A)

- **Incomplete checksums:** only MD5-16 prefixes were recorded for the local set; the
  device-resident dump family (the 01:1x–02:4x sessions) has sizes but no hashes.
- **Ambiguous timestamps:** the local file mtimes reflect the PULL time, not the
  capture time; the capture times come from the session names (device clock).
- **Inferred session associations:** r16diag_f17/crash are attributed by the session
  windows, not by an in-file marker.
- **Undocumented assumptions:** "one session = one build" (used for r16d_a) assumes
  no re-flash occurred inside a session; the assumption is plausible but unstated in
  ROUND15-A.
- **Artifact identity vs session identity:** ROUND15-A conflated them in the
  "Status" column; the corrected distinction: the artifact identity = the build
  whose bytes/markers the file contains; the session identity = which flash/run
  produced it. r16d_a: the artifact identity = **unknown** (no in-trace marker);
  the session identity = the r15-build session (inferred).

## Inventory scope limitation

The manifest covers the artifacts **currently accessible** (the device's mdlog1 tree
+ the local phase directory + the pulled temp files). It does **not** represent every
artifact that ever existed: sessions deleted during the flash-#16/#17 cleanups, any
logs on the server worktree, and the second AI's local copies are outside it. No
completeness claim is made.
