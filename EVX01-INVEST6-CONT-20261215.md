# EVX01 — Investigation 6 Continuation: The r240 Verdict & the Root Mechanism — 2026-12-15

From `d8df87f`; the highest-value next investigation executed (the r240-era
flash verdicts in the STATUS record).

## The r240 verdict chain (recovered)

| Record | Content |
|---|---|
| 11-09 21:07/21:34 | the phase-324 DONE + the r240 artifacts (modem-ver-240) |
| The phase-338 record | **r240-prime WAS FLASHED** — the A/B DB experiment: "r240-prime A/B DB-independent + PAIR LAW" ⇒ **the DB exonerated** |
| The phase-348 record (decisive) | the A/B life on **r247.img (3186e3c5) + the STOCK HTW DB (5353d505)** still contains **:135 (0,1,3) ×3** (~8 s cadence) ⇒ "the H-FEED-ORIGIN signature — byte-identical :135 recurrence under the DB swap = **DB exonerated**"; the DB closed as a wall candidate |

**⇒ The seven phase-324 changes (E1–E7, first compiled in r240) were PRESENT
when the failure signature PERSISTED — the corrected tables did NOT remove
the :135 feed wall.** The attribution link closes: the seven changes are
demonstrated NON-CURATIVE for the observed wall (and not demonstrated
causal for it).

## The root mechanism (the phase-348's banked decode)

1. **The verno-mismatch regeneration:** the HIAU-line builds (r215–r249:
   the flavor census) stamp the EL1_MIPI family at **VERNO 003**; the
   STOCK's HTC disk records = **~001** ⇒ the mismatch forces a **FULL
   REGENERATION from the tree's statics** (`nvram_get_eL1_default_value_to_write`
   → the memcpy from the `LTE_MIPI_*_EVENT_TABLE` statics) **under EITHER
   DB ⇒ the EL1_MIPI EVENT content is TREE-CONTROLLED regardless of the
   DB.** The PA-CONFIG family (@001) = the only class where the stock's
   calibration content passes through.
2. **The wall:** the walk consumes the tree-controlled (regenerated)
   records; the :135 class (the EPHY_ErrorCheck_TRx_Event_Type @0x1EC530)
   fires on the walked rows; the phase-340's decode adds the compile-time
   CW-table defaults (LTE_MIPI_INITIAL_CW/SLEEP_CW/ASM_ISOLATION) with
   (w0=0, type=0) rows → numData=0/para0=0 = the exact boot4 frame class.
3. **The EVX01's different class:** the EVX01 = the **LCSH flavor =
   verno 001** (the EL52=001 finding!) ⇒ **NO verno mismatch ⇒ NO forced
   regen ⇒ the STORED disk records serve directly** — the EVX01's runtime
   = the device's stored data (the Band-1 short-DATA question!), NOT the
   tree-static regen. **The failure mechanism changed class between the
   r24x line (the tree-controlled regen) and the EVX01 (the stored-record
   walk).**

## The corrected whole-record synthesis

| Era | Flavor | EL1_MIPI verno | The runtime record source | The observed wall |
|---|---|---|---|---|
| Stock | HTC HTW | 003 (its own) | its own records | none (READY) |
| r211a/b (LCSH!) | LCSH | 001 | the stored records (matched!) | the ePHY asserts (the sites 105→135) |
| r215–r249 (HIAU) | HIAU | 003 | **regen from the tree statics** (the mismatch!) | the :135 feed wall (DB-independent) |
| r234/r236 (HIAU) | HIAU | 003 | the regen path | the starved-SIM class + the re-entry (r236) |
| **The EVX01 (LCSH)** | LCSH | **001** | **the stored records** (no mismatch!) | the ePHY c:85 (the first trial) + the 521 (the SIM defect) |

⇒ **The EVX01 returned to the 001/stored-record class (like r211a) while
carrying the r236 SIM structure** — the two independent defects
(the stored-record walk + the re-entry) co-deployed for the first time.

## The remaining links

- The r247's :135 under the stock DB = the HIAU-line's terminal wall (the
  regen mechanism); the EVX01's c:85 = the stored-record walk's variant —
  the exact relationship between the two wall classes (the regen-content
  walk vs the stored-content walk) = the open RF question (the A-vs-B of
  the Band-1 data + the walk code's class difference).
- The phase-348's R2: the offline decode of the stock img's EPHY config
  buffer (the IMAGE-RESIDENT literal 0x00EA0200 vs the stock's) = "the
  only RCA-consistent root-fix line" — the standing root-fix candidate.

## Verdict

**The seven changes = non-curative (demonstrated); the DB = exonerated
(demonstrated); the HIAU wall = the verno-regen mechanism (decoded); the
EVX01 = a different class (the stored-record walk + the SIM re-entry,
co-deployed). NO-GO unchanged** — the root-fix line (the config-buffer
decode, the phase-348's R2) and the SIM correction remain the two open
engineering routes, both requiring their own authorizations.
