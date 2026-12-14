# EVX01 — Product-Configuration Provenance Review (from f2e0279) — 2026-12-15

Read-only. The independent band-profile audit's corrections accepted (the
union error; the 3 actual profiles; Band-20 presence ≠ service). This review
adds the source-level provenance.

## The provenance chain (established this pass)

| Evidence | Finding |
|---|---|
| `custom/modem/el1_rf/MT6795_LTE_MT6169_CUSTOM/lte_custom_drdi.c` | mtime **Jun 29** (predates the whole Nov–Dec project); **NO project backups** (the .orig/.bak set exists only for `lte_custom_mipi.c/h` — the EVFIX work) ⇒ **untouched by the project** |
| `lte_custom_drdi.h:47` | `EL1_CUSTOM_DYNAMIC_INIT_ENABLE 1 //Enable LTE DRDI on internal MT6795 SP` ⇒ the config = **the MTK internal reference (SP/EVB) design** |
| `el1CustomLteBand[3][14]` in that file | Set 0/1/2 = **exactly the three linked profiles** (1,3,7,17,38,39,40,41,8,5 / …,28 / 1,3,7,28,…) — the ELF's rows = this table, verbatim |
| `lte_custom_rf.c` (Jun 29, untouched) | the per-band DATA LIBRARY (RampData/PaOctLev/RSSIGain for many bands incl. **Band 20, 28, 17, 5**) — presence = library coverage, **NOT activation** (the activation = the DRDI rows) |
| The earlier r234 ELF | the same 3 rows + 5 zero positions ⇒ the profiles predate EVFIX (consistent: the reference config) |

## The answers (tasks 1–8)

1. **The original product config manifests for HIMAR_UHL:** NOT in the
   distribution. The only in-hand artifact carrying this product's band set
   (1,3,5,7,8,**20**,28,38,39,40,41 in that order) = the stock binary (its
   RSSI/table references + the device's 30-byte indicator).
2. **Does the distribution contain an officially supported config matching
   HIMAR_UHL + the stock identity? NO.** The tree ships the MTK reference
   (SP) DRDI config; no selectable profile contains Band 20; no profile row
   equals the stock order. The product profile exists only in the stock
   binary — an open source-side dependency.
3. **The three profiles' origin:** the MTK reference design (Jun 29, the
   "internal MT6795 SP" comment, the r234 evidence) — they **predate EVFIX**
   and were never adapted to this product.
4. **Dependencies:** PRESENT = the toolchain, the make flow, the per-band
   data library (incl. Band-20 objects). MISSING/UNAVAILABLE = the
   HIMAR_UHL DRDI band profile (the product's Set-0 rows), the
   profile/migration documentation, the expected DRDI status for this
   variant, the board-to-build mapping, the authenticated release process.
5. **The DB schema / RF provisioning documentation for this revision:**
   ABSENT (the standing vendor-documentation gap).
6. **The zero-size entries:** structural consequences of the reference
   profile's slot layout (the Set-0 rows' BandNone/unmapped slots) —
   intentional under the REFERENCE config, **never validated for this
   product**; not a demonstrated hardware defect.
7. **Kept separate:** the Band-1 EVENT/DATA discrepancy (A-vs-B) and the
   SIM re-entry defect (both stand on their own evidence).
8. **The authorized authentication/release process:** none demonstrated for
   custom firmware (unchanged).

## Unsupported assumptions (recorded)

- "Band 17 ⇒ a US market variant" — market inference from band names
  (withdrawn; the reference-design origin is the evidence-based statement).
- "Object presence (Band-20 RSSI/EtVinLut) = service capability" — no.
- "A one-band substitution repairs the config" — no (no profile row covers
  the stock set; no validated RF data/wiring/authorization follows).
- "Matching binary objects prove support" — no.

## The decision-ready summary

- **The exact supported product configuration:** available ONLY as the stock
  binary + the device indicator (the source-side equivalent = MISSING).
- **The provenance:** the tree = the MTK reference config, untouched by the
  project; the project's edits = the MIPI/EVFIX files only.
- **Missing vendor dependencies:** the HIMAR_UHL DRDI profile (rows + the
  intended zero-length entries + the Band-1 pairing rules), the
  board-to-build mapping, the provisioning/migration manifest, the
  authenticated release requirements.
- **Remaining engineering blockers:** the product-profile gap (above); the
  Band-1 A-vs-B; the SIM re-entry fix's compiled validation; the packaging
  authorization. All the prior gates stand.
- **GO / NO-GO: NO-GO for a compliant custom build.** The smallest
  owner-supplied inputs that would change this: (1) the HIMAR_UHL DRDI band
  profile (or the confirmation that the stock binary is its only form), and
  (2) the profile/pairing/migration documentation. Without them, any band
  substitution would be speculative — exactly what the review prohibits.
