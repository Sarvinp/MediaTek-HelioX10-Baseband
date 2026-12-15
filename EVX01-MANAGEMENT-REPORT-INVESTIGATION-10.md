# EVX01 Management Report — Investigation 10/10

**15 December 2026 · HTC One M9e (himaruhl) / MT6795 · Ten-investigation cycle
close-out · Review through 68d33e1 + the Investigation-10 verification**

## Executive summary

**Final release recommendation: NO-GO for a compliant custom EVX01 release.**
The ten-investigation cycle established a repeatable, tri-class-verified SIM
initialization defect (the re-entry), a separately-rooted RF initialization
failure chain (the stale-cache feed and its descendants), and a corrected,
internally-consistent historical record. No custom image has ever reached
SIM READY. The stock control #13 remains the only successful initialization
on record. The remaining blockers are a validated re-entry fix, an unknown
record-state prerequisite behind the stock success, and the absent
authenticated packaging route — the last being a platform-owner dependency
that no local evidence can satisfy.

## Original objective

A compliant custom EVX01 modem image for the HTC One M9e with legitimate
SIM READY, network registration and stable cellular service, preserving all
original security, authentication, integrity, hardware-validation and
fatal-reporting controls.

## Progress completed (Investigations 1–10)

- Full artifact provenance: the revision chain r211a→r253→EVX01/r15 with
  hash-verified identities; the r234/r236 builds recovered and verified.
- The SIM defect's source, compiled and deployed boundaries (phase-316 edit
  → r236 → the EVX01 line) — three evidence classes.
- The RF failure chain root: the r251-A fsd EL-cache hit (the DB bypassed)
  feeding the :135 storm; the seven phase-324 changes = non-curative.
- The persistent-record provenance: two generic synth generations, no
  calibration density; the factory 2G/NWSEL classes decoded.
- The EL52 chronology (November = 68eeb6f0 long-profile; December =
  26a65219 short-pattern; the transition moment = unobserved).
- The deployment matrix corrected (r234/r236 were Hermes-soaked; r219b's
  true verdict recovered).
- The final correction accepted: the EL52 change ≠ the build-flavor
  transition (r253 = HIAU/HIMAR_UHL; the version set = a separate event,
  the phase-350's 114 substitutions).

## Confirmed engineering findings

1. The SIM re-entry defect: the work block outside the r236_fired latch;
   unbounded recursion under the shared IMSI cache (source + dump + host
   model). Bounded-but-not-immune in r234 (the two-tick window).
2. The first device 521: the r246-era life (the first USIM-AUTH reach —
   ICCID + baseband properties populated — struck mid-AUTH), then the r15
   reconstruction (fill_ticks=55, fired=1, six 656-B frames).
3. The RF wall's data side: fsd served the stale generic cache (the DB
   bypassed entirely); the feed invariance (:135 byte-identical across
   content and DB changes).
4. No genuine custom SIM READY exists anywhere in the authorized records.
5. The stock control #13 = READY + registered (the only positive control);
   its record-state prerequisite = unknown.

## Corrected historical assumptions

- "r234/r236 never deployed" → they were Hermes-flashed for the soaks.
- "The EL52 change = the HIAU→LCSH transition" → the version set and the
  build flavor are separate events (r253 = HIAU with the r211a-version set).
- "Phase-356 regeneration proved the persistent = stock defaults" → true
  only for the .gone251 population and EL52; the ordinary live population
  = a different generic generation.
- "EVFIX = padding only" → seven genuine content changes (the phase-324
  E1–E7, now attributed).
- The phase-340 CW walk and the phase-348 R2 config-buffer lines = SUPERSEDED.

## Important discoveries from Investigations 1–10

- The r246 landmark: the only custom life ever reaching the AUTH stage.
- The 251-A law: the EL-cache hit class (a whole-DB bypass mechanism).
- The empty-TPC factory class (3d67651d) and the two-synth-generation
  fingerprint system.
- The EL52 era split (68eeb6f0 → 26a65219) with no observed writer.

## Current technical blockers

1. No validated re-entry fix (the source fix designed, never built/flashed).
2. The stock #13 success's record-state prerequisite = unidentified.
3. The RF feed's persistence into the December era = unproven.
4. No authenticated packaging/signing route (owner-only).

## Remaining uninvestigated areas

The pre-campaign HTC EL archive hunt (U-355-2 — the sole NVRAM-content
revival); the December EL52's writer; the #13-era record state; the
profile-selection inconsistency (the EVENT 0–8 vs 0–3 class).

## Engineering options

A. Owner-gated: the authenticated signing route → the compliant-build line
   (the re-entry fix + the all-checks build).
B. Offline: the U-355-2 archive hunt; the #13-prerequisite reconstruction.
C. Contingency: stock service (the #13 procedure) with the custom campaign
   frozen as documentation.

## Delivery risks

The signing route may not exist for one-off custom firmware; the
record-state prerequisite may be unrecoverable without the pre-campaign
archive; each device validation consumes a flash cycle with rollback risk.

## Required management decisions

1. Authorize (or permanently decline) the signing-route pursuit with the
   platform owner.
2. Authorize the U-355-2 pre-campaign archive hunt.
3. Decide the custom line's continuation vs the stock-service contingency.

## Final release recommendation

**NO-GO.** The acceptance criteria (custom functionality, normal
initialization, legitimate READY, registration, a service check, zero 521,
zero ePHY fatals, zero restarts over the matched stock window, all checks
active) are not met and cannot be met without the signing route and a
validated re-entry fix. SIM READY is NOT claimed repaired.
