# EVX01 — Round 16 Independent Review (2026-12-14)

Read-only, documentation-focused. Continue from `f1db64f`; the Round 15 reports are
preserved as historical records; this round corrects them in separate files.

## 1. Corrections to Round 15 (ROUND16-A)

- The +0x180 placement is shared by v3/v3b/v4 and is exculpated as the v3-vs-v3b
  discriminator; the residual layout differences are unlisted and unexcluded.
- The v3 DIAG runtime = **UNMEASURED** (the "never emitted" claim withdrawn).
- The [EXC] counts are not the storm evidence (the TRACE-ALIGN retraction applied).
- The build-environment and configuration eliminations narrowed to the evidence.
- The hypothesis recount: **VERIFIED = 5** (H1/H2/H5/H6/H7), STRONGLY SUPPORTED = 3,
  PLAUSIBLE = 1, UNCONFIRMED = 3, RETRACTED = 4, BLOCKED = 1, UNMEASURED = 2.
- The v3 "booted" = a reported outcome, not an independently reproduced measurement.

## 2. Verified conclusions (direct observation, reproduced)

- f15_ref = the r15 runtime reference (the ROM match + the literal anchor).
- The #17 assert = the walk into the zero-type record 4 (the frame + the code).
- EL52_001 recs 4–5 zero on disk; the RAM copies faithful.
- The assert-path code logic identical across the four builds (the analyzed functions).
- The .bss placements per build (the literal-anchored).

## 3. Reported but independently unverified

- The v3 boot phases (the historical session reports).
- The r16d_a session attribution (the inferred "one session = one build").
- The second AI's frame values ([sp+172]=1, [sp+180]=0) — accepted, partially
  reproduced (the r5 pointer), not fully re-derived.

## 4. Remaining hypotheses (the register after corrections)

1. The v3b-only diagnostic changes break the boot via an unlisted layout/runtime
   effect (PLAUSIBLE; the +0x180 shift exculpated).
2. The calibration pair defect vs the template norm (BLOCKED on the reference).
3. The SIM receive corruption vs the driver decision (UNCONFIRMED; the metadata missing).
4. The TOUT timing divergence (UNCONFIRMED; the hardware timing missing).

## 5. Missing evidence (the ranked list)

See ROUND16-D (the 7-item inventory with the necessity/lab/privacy columns).

## 6. Limitations of the current investigation

- The artifact manifest covers the accessible set only — not every artifact that
  ever existed (the deleted sessions, the server-side logs, the second AI's copies
  are outside it).
- The evidence quality is uneven: the strongest chains (the identity, the assert)
  are direct/reproduced; the build-behavior and SIM-causal chains rest on reports
  and inference.
- The negative-evidence discipline is now explicit: an absent print ≠ an absent event.

## 7. Questions requiring a qualified hardware/firmware specialist

- Reading the EL31_000 event-row semantics from the vendor documentation (is
  "2,2,5,1,0x208,0" formally a range demand?) — the current reading is structural
  inference.
- The v3b-vs-v3 link delta (what moved besides the shared +0x180) — needs the map
  or the toolchain insight.
- The 521's allocation-path semantics (whether the re-selection loop's exhaustion
  is the designed assert condition).

## 8. Updated artifact inventory

ROUND15-A's manifest stands with the ROUND16-B qualifications: the MD5-16 prefixes
only, the local mtimes = the pull times, the session associations inferred, and
the artifact-vs-session identity distinction now explicit (r16d_a: the artifact
identity = unknown; the session identity = the r15-build session).

## 9. Decisions requiring explicit user approval

1. The donor-device calibration pull (read-only but third-party; consent + a state
   check + a bounded window — not "zero-risk without qualification").
2. Any flash (the walk-chain instrumentation / the v3-instrument validation).
3. The GitHub token for the pending push (the evidence chain through this commit).
4. Any laboratory arrangement (the dummy-USIM protocol validation, the SIM timing
   capture).

## Closing

Round 16 produced no new measurements — by design. Its output is a consistent,
defensible evidence base: every conclusion now carries its evidence class, every
retraction is linked, and the next experimental step is gated on the owner's
approval with the risk qualifications stated.
