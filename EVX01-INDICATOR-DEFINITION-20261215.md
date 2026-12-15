# EVX01 — lteBandIndArray Defining Source & the Band-1 Length Reconciliation — 2026-12-15

From b10db4e §6 (the technical handoff). Read-only; the existing maps,
sources, and backups only. No regeneration, no flags, no substitutions.

## 1) The defining object (map-verified, both builds)

| Build | lteBandIndArray | The defining object (from the linker map) |
|---|---|---|
| r234 (HIAU) | 0xF278061C, `.data.lteBandIndArray` (map line 162197/162199) | `./build/MT6795_HIAU/…/lib/libephy_ext.a(ephy_rf_custom_data.obj)` (map line 265108) |
| EVX01 (LCSH) | 0xF2780614 (map line 162198/162200) | `./build/LCSH6795_LWT_L/…/lib/libephy_ext.a(ephy_rf_custom_data.obj)` (map line 265109) |

**The defining source = `modem/ephy/ephy_ext/ephy_rf_custom_data.c`, line
285: `LTE_Band lteBandIndArray[LTE_AUGMENTED_BAND_ARRAY_NUM] = …`** — the
closed-library source, present in the tree. The declarations at
`interface/modem/lte/el1_rf_public.h:1111/1154` = externs (references, as
the handoff anticipated); `nvram_el1def.c` = the DWARF CU of the referencing
NVRAM definitions — neither defines it.

## 2) The historical provenance (the decisive fact)

`diff ephy_rf_custom_data.c.orig-290 → current` = **0 lines**; the same for
`.orig-360`; `.orig-361` (Nov 11) is an identical snapshot. **The file is
UNCHANGED since the Jun-29 reference drop — the project never edited it.**
The linked 30-byte indicator (the 10-band reference list) is the MTK
reference content, identically inherited by r234 and EVX01 — consistent with
the ELF file-group evidence and the shared SHA
(`8a546f0a…`). The runtime 30-byte indicator (the stock-matching 11-band) is
**not** this object's content — it is written at runtime by the RF-settings
loader (the same NVRAM-load class as the Band-1 DATA); the exact writer
function's execution record remains unobserved (per the handoff's rule: the
order is marked UNKNOWN where no record exists).

## 3) The Band-1 EVENT length reconciliation (declared vs populated vs runtime)

| Table | r234 | EVX01 | The reconciliation |
|---|---|---|---|
| Primary RX EVENT declared | 48 B | 300 B | **The EVX01 = the r234's 4 active rows + 252 zero bytes** (the daily report's own prefix finding). The padding = the EVFIX-era fix for the historical r253-era **overrun** (the r253-era object ended after the 4 rows with no terminator; the walker ran past the object — the earlier campaign's decoded (0,1,3)-assertion mechanism). The EVX01's padded zero 5th row = the walk's terminator (a zero V stops the walk). **The padding is a protective change, not a new profile.** |
| Primary RX DATA declared | 432 B | 432 B | identical; the excluded 48 B (vs the stock's 480) = the all-zero record 9 |
| Set1/Set2 EVENT | 36 B | 300 B | the same padding class |
| Set1/Set2 DATA | 288 B | 288 B | identical |
| The populated records | the 4 active rows (the 2–5 range included) = the same in both | | |
| The runtime | the EVENT = the linked padded primary; the DATA = the NVRAM's Set1-profile (records 0–3) | | the pairing question = the DATA side (the A-vs-B provenance), unchanged |

**Declared sizes ≠ populated records ≠ runtime observations** — now
explicitly reconciled: the declared EVENT growth = the EVFIX padding; the
populated rows = unchanged since r234; the runtime DATA = the loaded store.

## 4) The unresolved assumptions (named)

- The runtime indicator's writer (the exact load call and its order relative
  to the Band-1 DATA load) = no execution record ⇒ UNKNOWN.
- Whether the stock's runtime uses the same load path (no stock runtime
  observation) ⇒ UNKNOWN.
- The Band-1 DATA's short profile provenance (the selection vs the
  contamination) ⇒ the standing A-vs-B.
- The ADC action's execution (availability ≠ execution; the enable flag was
  clear at both captures) ⇒ UNKNOWN.

## 5) The next engineering decision

The defining-source question is CLOSED (the reference object, untouched).
The remaining P0 items are unchanged and now precisely scoped: (a) the RF
engineer's Band-1 pair provenance (the A-vs-B data question — the writer/
selection records, or the matched stock runtime observation); (b) the
release owner's authentication route; (c) the SIM firmware engineer's
contract validation. **No new build decision is supportable from this
pass's evidence** — the configuration provenance is complete (the reference
drop = the source of every linked divergence; the EVFIX = the padding class
only; the runtime = the device's loaded data).

All original validation, security, integrity, and fatal-reporting controls
preserved; no build, regeneration, flash, or device action.
