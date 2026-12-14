# EVX01 — Final Compatibility Assessment: BUILD, not DATA — 2026-12-15

From `e542ab8`; read-only. The owner's contradiction is RESOLVED in the
owner's favor: **the failure is a firmware-BUILD compatibility problem, not a
missing vendor dependency.**

## 1 — Same design target: CONFIRMED

| Dimension | Stock | EVX01 | Verdict |
|---|---|---|---|
| Release family | LR9.W1423.MD.LWTG.MP (the device's DbgInfo: `_LR9.W1423.MD.LWTG.MP_MT6795_HIMAR_UHL_…`) | MOLY.LR9.W1423.MD.LWTG.MP.EVX01 (banner verified) | **the same** |
| RF variant | 1506V24P59 (the MDDB name) | the same MDDB in use | **the same** |
| Target | MT6795 HIMAR_UHL (M9e) | LCSH6795_LWT_L | **the same** |
| Calibration schema | the MDDB/NVRAM pair (on device) | the same pair (the current live pairing) | **the same** |

## 2 — The zero-valued records: VALID PLACEHOLDERS, not defects

The project's own Phase-375 table audit (mipi-table-comparison.txt, Dec 7):
the six zeroed walked slots = **RX/TX slots 12–14 = the BandNone destinations
(unused-band entries)**; **all 28 recovered records pass their NVRAM
checksums and match both the pre-corruption store copy and the MDDB decode
byte-for-byte.** The stock walks these same records and reaches SIM READY.
⇒ **The "defective calibration / missing reference pair" classification is
RETRACTED: the data is schema-valid, and the stock IS the same-variant
reference — and it works.**

## 3 — The actual incompatibility: the EVX01's linked table defaults

The same audit: "the stock comparison exposes **a Band 1 TX difference and
two conditional RX payload mismatches**" between the EVX01's linked defaults
and the stock's. The first EVX01 trial's own analysis: the EVFIX-family
300B-terminated EVENT tables **changed the walk inputs** — the walk reaches
the zero-type BandNone records and the ephy validation fires. The stock's
walk handles the same data without the assert. **The failing domain = the
firmware build's table/walk content.**

## 4 — The failure domains, separated

| Domain | Status |
|---|---|
| Hardware configuration compatibility | ✅ (the same variant; the valid placeholder data) |
| **Firmware build compatibility** | ❌ **the failing domain** (the Band-1 TX + the 2 conditional RX deltas) |
| SIM initialization lifecycle | ❌ the re-entry defect (confirmed, three-layer evidence, V5) |
| Resource ownership | ❌ the dead allocation + the no-cancel contract (V5) — corrected in the design |
| Firmware authenticity / supported deployment | the unsigned-custom prerequisite (the boot bypass = inherent to ANY custom image; the stock is the only signature-verified config) |

## 5 — The re-classified contracts (per the evidence)

- **Callback identity:** the file index = INFERRED (strong — the disasm's
  [para+4] and the capture's msg+8; the full cnf layout unconfirmed).
- **Cancellation:** VERIFIED-NONEXISTENT (the l4c disasm = fire-and-forget;
  no cancel API anywhere in the path).
- **Resource ownership:** VERIFIED (the refcounted-buffer contract, the
  double-free guard = fatal 0x433; the balanced release = the caller free).

## 6 — The officially supported configuration

**The stock configuration itself** (the stock img + the stock MDDB + the
signature chain) — the only all-checks configuration; #13 proved it serves.
Any custom image is inherently outside the signature chain (the boot bypass
= the device-level prerequisite, unchanged).

## 7 — The decision table

| Category | Item |
|---|---|
| **Confirmed facts** | The same release family/variant/target/schema; the zeroed records = valid BandNone placeholders (checksummed, MDDB-consistent); the stock = READY on this handset+SIM; the EVX01's ephy assert = the walk into the BandNone records via the build's own table deltas; the re-entry defect (three layers); the refcount/no-cancel contracts |
| **Unsupported assumptions (retracted or open)** | ~~the defective-calibration / missing-reference-pair explanation~~ (RETRACTED); the cnf identity-field layout; the post-reset queue semantics; the compiled behavior of the corrections |
| **Missing vendor dependencies** | **NONE required for the compliant route** — the "reference pair" was a false dependency; the reference = the stock (in hand!) |
| **Supported engineering options** | (1) **The compliant source build REOPENS:** align the EVX01's Band-1 TX entry + the two conditional RX entries with the stock's schema-consistent values (a bounded, reviewable source-table change — NOT a calibration change; the tables are the firmware's linked defaults), + the reviewed re-entry correction, + a full build with ALL checks active; (2) the stock service recovery (the contingency); (3) the source-level closure record |
| **Exact remaining blockers** | (a) the authorization for the ONE build (the no-relink lift — the same smallest authorization as before); (b) the table-alignment authoring (the 3 named deltas, verified against the stock bytes); (c) the device acceptance under its own approval |
| **Estimated time per authorized option** | The table alignment: ~2–4 h (the deltas are named and the stock bytes are in hand); the re-entry fix: already authored (the reviewed patch); the build+pack+offline verification: ~3–5 h; the device acceptance: the ~8-min matched window + the service check. The stock contingency: ~30 min. (Estimates, not guaranteed delivery.) |

## Conclusion

**The existing failure is a BUILD compatibility problem, not a missing
vendor dependency.** The compliant custom route is therefore technically
open within the source tree: correct the three named table deltas to the
stock-consistent values, apply the reviewed re-entry correction, build with
every check active. The ePHY data prerequisite is GONE (the data was never
defective). The remaining gate = the single-build authorization + the device
acceptance.

No calibration/firmware modification, no bypass, no suppression, no
subscriber data, no device operation was performed.
