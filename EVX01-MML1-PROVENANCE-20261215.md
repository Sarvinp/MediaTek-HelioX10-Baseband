# EVX01 — MML1 Dynamic-Init Configuration: Provenance Traced (from c228d5a) — 2026-12-15

Strictly read-only, time-boxed. The independent configuration review accepted
(the "missing eleven-band DRDI row" assumption withdrawn; the naming
provenance corroborated by r234_new.log).

## 1) The archived inputs (located, digests at the record level)

| Input | Path | Note |
|---|---|---|
| The HIAU project mak | `make/MT6795_HIAU(LWG_DSDS_CUSTOM).mak` | BRANCH := …MT6795_HIMAR_UHL (line 149) |
| The HIAU EXT config | `make/custom_config/MT6795_HIAU(LWG_DSDS_CUSTOM)_EXT.mak` (+ `.orig-217`) | present |
| The generated merged mak (r234) | `build/MT6795_HIAU/LWG_DSDS_CUSTOM/bin/~MT6795_HIAU(LWG_DSDS_CUSTOM).mak` | the historical r234 build's |
| The r234 DbgInfoGen config | `build/MT6795_HIAU/LWG_DSDS_CUSTOM/tmp/~DbgInfoGen.cfg` (line 7 = the merged name) | corroborates the BRANCH+PROJECT naming |
| The MML1 action source | `custom/modem/mml1_rf/MT6795_MMRF_DRDI_CUSTOM/mml1_custom_drdi.c/.h` | the action table + the controlling defines |
| The EL1 band rows | `custom/modem/el1_rf/…/lte_custom_drdi.c` (el1CustomLteBand) | the three reference profiles |
| The band-indicator history | `lteBandIndArray` present ONLY in `lte_custom_mipi.c.r172/r173/r179.bak` — **absent from the current file** | an EVFIX-era change to the indicator input |

## 2) The effective-input tracing (per the four targets)

| Target | Selected source | Controlling definition | Last effective assignment | Finding |
|---|---|---|---|---|
| `mml1CustomActionTable` | `mml1_custom_drdi.c` | **`MML1_CUSTOM_ADC_ENABLE (1)`** @`mml1_custom_drdi.h:67` — "MT6795 SP use ADC for DRDI detection"; GPIO=0; **no mak override in EITHER project** | the header default | **The middle action = the ADC handler, ON in both customs; the stock's linked table = all NULL ⇒ the stock ran with it OFF. The difference = the reference header's default, inherited identically by r234 AND EVX01.** |
| `el1CustomLteBand` | `lte_custom_drdi.c` | the literal table (no ifdef on the rows; Set1/2 under `EL1_CUSTOM_DYNAMIC_INIT_ENABLE 1` @`lte_custom_drdi.h:47`, "internal MT6795 SP") | the source literal | the same three reference rows in both customs (the 84-byte match) |
| `lteBandIndArray` | `lte_custom_mipi.c` (HISTORICAL: the .r172/r173/r179 backups) | — | **removed from the current file** (0 hits) | the indicator input changed during the project's own EVFIX era — a project-side divergence, distinct from the reference defaults |
| The ePHY runtime enable | the EPHY_CUSTOM_DynamicInit path's outer condition | (the closed-lib path; the snapshots show the enable flag CLEAR at capture) | — | the outer ePHY condition held FALSE at capture in both snapshots; the execution history unknown |

**Both custom projects inherited the SAME RF component set** (MMRF_DRDI_CUSTOM + LTE_MT6169_CUSTOM + the reference headers) — the MML1/EL1 divergences predate the LCSH choice and are not EVFIX-attributable (except lteBandIndArray, which IS a project-era change).

**MML1 action availability ≠ EL1 activation ≠ runtime selection:** the action
table's ADC entry (available in both customs) is only the MML1-side
availability; the EL1 dynamic init (the profile rows) is a separate
mechanism; and the runtime enable (the ePHY outer condition) was CLEAR at
both captures — so the observed snapshots never demonstrated the dynamic
path executing. The causal link from the MML1 difference to the ePHY fatal
remains UNPROVEN.

## 3) The reconciliation

**The earliest proven configuration divergence = the source drop's reference
defaults themselves** — the MML1 ADC action ON (the "MT6795 SP" comment) and
the three reference DRDI band rows — versus the stock's production-linked
values (the all-NULL action table; the 11-band indicator). Both divergences
occur identically in r234 (9 Nov) and EVX01 (3 Dec): they predate the
LCSH/EVX01 build choice. The lteBandIndArray removal = the one project-era
(≈r172+, pre-r210a) input change, separate from these.

**No release-specific manifest** (primary-vs-dynamic, zero-size semantics,
board mapping, provisioning) exists anywhere in the inspected distribution —
the standing documentation gap.

## 4) The comparison table (the required single deliverable)

| Item | Stock | r234 + EVX01 (identical) | Earliest provenance | Causal link to the ePHY fatal |
|---|---|---|---|---|
| MML1 action table | all three NULL (implied false) | the ADC action present (the reference header default) | the V24 reference drop (pre-r234) | **UNPROVEN** — the runtime enable was clear at both captures; no execution evidence |
| el1CustomLteBand | (its own 11-band indicator, stored separately) | the three reference rows | the V24 reference drop (pre-r234) | indirect at most (the Band-1 pairing question is separate) |
| lteBandIndArray | (its 30-byte indicator) | present pre-r172, REMOVED in the current EVFIX file | the project's EVFIX era (≈r172) | unknown; a project-side change deserving its own review |
| Zero-size entries | positive sizes | four named + one BandNone | the reference profile layout | intent unknown (no docs) |

**Missing records and their owners:** the release-specific configuration
manifest (the production settings for the MML1 actions, the DRDI rows, the
indicator, the zero-size semantics) — the platform owner (HTC = discontinued;
the internal source custodian as the fallback); the dated input history
separating the drop's defaults from any project edit — the build owner's
records; the matched stock runtime RF observation — none exists.

**Authentication:** no approved custom signing/verification process is
documented anywhere in the inspected records (unchanged).

## Verdict

**HOLD — the evidence is complete at the provenance level and insufficient
at the causality level.** The newly verified MML1 difference is a REFERENCE-
DEFAULT divergence (pre-r234, shared by both customs), not a missing
component and not demonstrably the ePHY fatal's cause (the runtime enable was
clear at both captures). The Band-1 pairing, the SIM re-entry, and the
authentication route remain the separate standing gates. No rebuild, no
substitution, no assumption of a missing eleven-band row.
