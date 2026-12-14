# EVX01 — Supported-Configuration Compatibility Review (from 7487998) — 2026-12-15

Read-only. The O-A audit's findings accepted; this review adds the
linked-object band inventory and the record-based variant analysis.

## The demonstrated variant mismatch (NEW — object-level)

The EVX01 ELF's linked MIPI objects (RX+TX per band): **Band 1, 3, 5, 7, 8,
17, 28, 38, 39, 40, 41.**
The device's runtime band indicator (= the stock's, all 30 bytes matching):
**Band 1, 3, 5, 7, 8, 20, 28, 38, 39, 40, 41.**

⇒ **The EVX01 build carries Band 17 instead of Band 20** — one band of eleven
swapped; ten match. Band 17 and Band 20 are market-variant bands (the
US-family 700 MHz vs the EU-family 800 MHz). This is consistent with the
source tree's own artifacts: the dual-SIM template comment ("I test it on
TF68"), the DSDS_CUSTOM build paths, and the nine differing slot labels the
O-A audit measured. **The EVX01 source release's default RF configuration =
a different product variant than this handset's.** The five zero-size
positions (the runtime bands with a zero primary RX_DATA size in the EVX01)
and the slot-order differences are the downstream symptoms of this variant
mismatch. **This is a DEMONSTRATED configuration incompatibility — distinct
from both the Band-1 data question and the SIM defect.**

## 1–2) The supported RF configuration for this hardware

The only authoritative in-hand record = the stock image + its paired MDDB
(variant 1.1506V24P59.2508.1112_HTW) + the device's own band indicator
(11 bands incl. 20). The intended DRDI status for this variant = NOT
documented anywhere in the project (the stock's runtime DRDI = never
measured). No vendor documentation exists (the standing gap).

## 3) Was the EVX01 release configured for a different variant?

**YES — demonstrated at the linked-object level** (the Band-17-not-20
inventory above). The correct variant's band set (with 20, without 17) is
NOT present as linked objects; the build requires a band-configuration
correction at the source level (a documented product-config change, not a
calibration change).

## 4) The compatibility requirements

Persistent RF records (the NVRAM, in the stock/indicator's band order) ↔ the
firmware's slot-based reader ↔ the linked size/pointer arrays: consistent
only when the firmware's band list matches the device's. With the variant
mismatch, slot-based reads mis-map (the O-A audit's nine label differences
and five zero sizes). The DB schema = the same class (the paired MDDB);
the record sizes/versions = per-band objects (the phase-375 audit).

## 5) Does the project distribution contain the correct configuration?

The stock artifacts (in hand) = the correct variant's reference (the
indicator + the MDDB + the linked Band-1 default). **The EVX01 source tree
does NOT carry this variant's band set as its linked defaults** — the
correction (17→20 and the slot order) must be authored from the stock
reference. All legitimate build dependencies (the toolchain, the make flow)
= present; the missing items remain DOCUMENTS (the profile/DRDI/migration
rules).

## 6) The band-list reconciliation

The mismatch (17 vs 20; the slot orders) = **demonstrated incompatibility**,
not historical drift within this handset (the indicator = the stock's, stable
across the trials). The five zero-size positions = consistent with the
variant mismatch (the device's bands falling on the EVX01's unmapped/BandNone
slots); a zero size alone does not establish a fault, but the systematic
five-slot pattern + the object inventory = the coherent variant explanation.

## 7) Demonstrated vs drift vs missing evidence

- **Demonstrated:** the variant band mismatch (17↔20, the object inventory);
  the Band-1 mixed pair (byte-level, prior rounds); the SIM re-entry defect;
  the NVRAM era-instability (EL08).
- **Not demonstrable from existing records:** the pre-crash EL52 content; the
  stock's runtime DRDI/pairing; the crash-era write authorship.
- **Drift vs incompatibility:** the band mismatch = an incompatibility of
  the source config vs the hardware; the EL52's short profile = either the
  device's legitimate data or the crash-era drift (A-vs-B, still open).

## 8) The supported authenticated release route

Unchanged: none demonstrated for custom firmware (the signature chain fails
for unsigned images; the stock = the only authenticated configuration).

## The compatibility matrix (decision-ready)

| Domain | Status | Class |
|---|---|---|
| Release family / platform / format / DB schema | compatible (artifact-verified) | VERIFIED |
| **The RF band set (the product variant)** | **INCOMPATIBLE (17 vs 20; the slot order; the five zero sizes)** | **DEMONSTRATED (object-level)** |
| The Band-1 DATA content (the record-4 walk) | A-vs-B unresolved (the selection vs the contamination) | OPEN |
| The stock's runtime pairing/DRDI | never observed | MISSING EVIDENCE |
| The SIM lifecycle | the re-entry defect (independent) | CONFIRMED |
| The authenticated custom route | none | VERIFIED-negative |

## GO / NO-GO (honest)

**NO-GO for the compliant custom build today.** The demonstrated variant
mismatch adds a REQUIRED source correction (the band configuration
17→20 + the slot order) to the already-open items (the Band-1 A-vs-B; the
SIM re-entry fix; the packaging authorization). The corrected-band-set build
becomes a legitimate candidate hypothesis for the RF failure — but the
Band-1 record-4 failure is NOT explained by the 17↔20 swap (Band 1 is
common to both variants), so A-vs-B must still be decided. The
highest-value next steps: (1) the platform-owner's variant/profile
confirmation (Band 20, the DRDI status, the migration rules); (2) the
existing-records hunt for a pre-failure/#13-matched RF observation (the O-A
audit's own recommendation); (3) O1 remains on hold (its confounds stand).
