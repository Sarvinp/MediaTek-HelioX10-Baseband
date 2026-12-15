# EVX01 — Section-7 Execution: Band-1 Provenance & the Seven Changes — 2026-12-15

From `547f391`, strictly read-only, time-boxed. No repetition of the
indicator-definition search; no experiments.

## 1) The Band-1 RX failure: the earliest existing evidence (source → destination)

| Item | The earliest existing evidence | Class |
|---|---|---|
| The primary band indicator's source | the linked 30-B = `ephy_rf_custom_data.c:285` (the Jun-29 reference, untouched — `547f391`); the RUNTIME 30-B (the stock-matching 11-band) = written by the RF-settings load (the NVRAM class) — **the writer function's execution record: ABSENT** | linked = map-verified; runtime-writer = unknown |
| The Band-1 RX EVENT's source | `libcustom.a(lte_custom_mipi.obj)` — **the project's own EVFIX file** (the map: `LTE_Band1_MIPI_RX_EVENT → ./build/LCSH…/lib/libcustom.a(lte_custom_mipi.obj)` line 202002) | map-verified |
| The Band-1 RX DATA's source | the SAME member (`libcustom.a(lte_custom_mipi.obj)`, map line 201999) — the linked 432-B default (identical to the stock's first 432 B) | map-verified |
| The runtime DATA's source | the NVRAM store (EL52_001's Band-1 = the Set1-profile pattern — byte-verified earlier) loaded into the primary destination | verified (the disk→runtime chain) |
| The destination | the primary object's own address (0xF279A88C) + the destination copies — both observed in the #15/#17 dumps | dump-verified |
| The relative order | NO execution record exists ordering the indicator write vs the DATA load vs the walk — **UNKNOWN** (per the handoff's rule) | absent |
| Did the failing attempt consume the captured values? | **YES — by identity:** the #17 crash IS the capture (the same dump: the walk's record-4 = the same runtime state the region analysis read) | dump-verified |

**Possible code paths ≠ observed execution:** the loader path (the NVRAM
read → the destination write) and the walk path are code-verified; their
actual ordering and the ADC/dynamic-init execution remain unobserved.

## 2) The archived matched stock evidence for the same stage

**ABSENT** — no stock runtime RF capture exists (the stock never crashed; no
EE dump was ever taken under the stock control). The EL08 change does not
establish any EL52 write (accepted). No single-loader/profile-selection/
damaged-calibration/exhaustive-two-cause assumption is made.

## 3) The seven-changes reconciliation table (the change history)

**The defining member for ALL the MIPI objects = the project's
`libcustom.a(lte_custom_mipi.obj)`** (the map: Band-1/3/17 objects all
resolve there). The r234 input ≈ the `.orig-345` snapshot state (Nov 10
04:25, taken before the phase-345 edit — the file state as of the Nov-9
r234 build); the EVX01 input = the current file (Nov 14 12:50). The
r234→EVX01 source delta = the `.orig-345 → current` evolution (2,098 diff
lines — the value rows; the band-name declarations are unchanged, which is
why a name-grep finds nothing).

| Object (r234 → EVX01) | The last known earlier value | The first known changed value | Relevance to the failing path | Attribution |
|---|---|---|---|---|
| Band 3 RX EVENT 24→300 | the 24-B 2-row form (r234, = the .orig-345-era state) | the padded 300-B + the one-byte range-end change (8 vs 11) | **none demonstrated** — not the Band-1 path; the failing walk = the Band-1 slot 1 | the post-r234 lte_custom_mipi.c edits (Nov 10–14, the phase-345+ era); **the exact per-change phase = open** (the intermediate snapshots' value-row diff not performed) |
| Band 5 RX EVENT 24→300 | same class | the same one-byte change | none demonstrated | same |
| Band 8 RX EVENT 24→300 | same class | the same one-byte change | none demonstrated | same |
| Band 17 RX EVENT 24→300 | same class | the range-end 9 vs 11 | none demonstrated | same |
| Band 5 TX EVENT 48→300 | the 48-B 4-row form | 18 B differ; 4 nonzero rows → 3 | none demonstrated (TX-side) | same |
| Band 17 RX DATA 288→528 | the 288-B form | 48 B differ in the overlap; the declared size 240→480 | none demonstrated | same |
| Band 5 TX DATA 624→432 | the 624-B form | 152 B differ; the declared size 576→384 | none demonstrated | same |

**The prior "EVFIX = padding only" conclusion is CORRECTED:** EVFIX's
EVENT-padding class covered 32 objects, but the r234→EVX01 delta ALSO
contains these **seven genuine content changes** (all in the project's
lte_custom_mipi.c lineage, post-r234). None is the Band-1 RX object. The
attribution to a specific phase (and any role in either failure) = OPEN —
no intermediate ELF artifacts between r234 (Nov 9) and EVX01 (Dec 3) exist
in the inspected records to pin the first-changed build; the source
snapshots exist but a value-row-level diff per phase was not performed in
this time-box.

## 4) SIM and authentication (kept separate)

- The SIM re-entry defect: confirmed; the first unresolved ownership/error
  contract = **the read_cnf callback identity field** (the file-index
  attribution) and the terminal-failure dispatch contract — owner: the SIM
  firmware engineer (P0 per the daily report).
- The authenticated release process: **undocumented** — owner: the release
  owner (P0).

## Decision

**NO-GO (unchanged).** The Band-1 priority stands exactly as before: the
failing attempt provably consumed the captured runtime values; the runtime
DATA's provenance (the A-vs-B question) and the writer/ordering records
remain the missing evidence; no stock-matched runtime record exists. The
seven content changes are real, post-r234, project-side, and NOT on the
demonstrated failing path — their attribution and any causal role remain
open (the missing record = the intermediate build artifacts or a
phase-level value diff of the lte_custom_mipi.c snapshots — build owner).

Missing records and owners: the Band-1 runtime-writer/order record (the RF
engineer's stock-matched observation — none exists); the intermediate
r234→EVX01 build artifacts (the build owner); the SIM contracts (the SIM
firmware engineer); the authentication process (the release owner).
