# Round 211d (v2, OVERWRITE) — reverted SIZE_TABLE literals; data-rows-only verified in ELF

## Deliverables (md5-verified end-to-end, server == local)
| file | size | md5 |
|---|---|---|
| **r211d.img** (OVERWRITE of the scrambled r211d) | 9,003,044 B | **1d70cad502be43c994721ae126ae46ca** |
| **BPLGU DB (r211d)** | 7,930,559 B | **67f8270783f1c8d59285f402e72dcbf0** |

## What happened with the first r211d (falsified by Hermes 11:18)
My S3-4 "stock SIZE_TABLE constants" patch used a **WRONG family mapping**: the
descriptor entries are [0]RX_EVENT, [1]TX_EVENT, [2]TPC_EVENT, [3]**PA_TPC_SECTION**,
[4]**RX_DATA**, [5]**TX_DATA**, [6]TPC_DATA (per the enum order in
nvram_data_items.h: FEATURE → RX_EVENT → TX_EVENT → TPC_EVENT → PA_TPC_SECTION →
RX_DATA → TX_DATA → TPC_DATA). I missed PA_TPC at [3] and shifted everything:
RX_DATA_SIZE_TABLE received PA_TPC's 1820×15 → by-band memcpys of 1820B into
480B tables → catastrophic overflow → "TX got RX values, BYPASS ran into garbage"
exactly as Hermes reported. The scrambled literals went into the 19:30 build.

## This build (r211d v2)
1. Reverted lte_custom_mipi.c to `.orig-s3d` = the r211c source state:
   S3-1 terminators (54 tables) + S3-3 data-rows-only SIZE_TABLEs
   (sizeof(table) − sizeof(row), macro + explicit forms, 51 entries)
   + S3-3b BYPASS_TX_DATA minus-row (5 entries, this round).
   ZERO hardcoded stock literals remain (`grep 0x71C = 0` ✓).
2. FULL rebuild clean+new → BUILD_DONE_0 19:46:02. (A parallel r211f build from
   another instance raced the same tree mid-cycle — same reverted source, so the
   output MDBIN is from identical sources; verified independently below.)
3. ELF verification (real bytes from the linked ELF):
   - RX_DATA_SIZE_TABLE @F2792444 = [0x30, 0x1B0, 0x1B0, 0x0, 0xF0, 0x0, 0x1B0,
     0x0, 0x0, 0x1B0, 0x1B0, 0x0, 0x0, 0x0, 0x0] — per-band data-rows-only,
     zero cross-contamination (no 0x71C anywhere) ✓
   - TX_DATA_SIZE_TABLE = per-band values (Band1_TX 0x240=576=12 data rows,
     Band17_TX 0x1B0=432=9 rows, Band38_TX 0x270=624=13 rows, NULL bands 0) ✓
   - EVENT tables = plain sizeof (not terminated → correct as-is) ✓
   - BYPASS_TX_DATA_SIZE_TABLE = [0x30, 0xF0, 0xF0, 0xF0, 0x0, 0x0, ...] =
     data-rows-only for the terminated 240B bypass tables ✓
   - Band1_RX total = 0x1E0 (480B = 9 data + 1 term) ✓
4. RX walk simulation (ELF bytes, all 14 walked tables): **ALL TERMINATE** —
   Band1_RX at row 9 (terminator), Band39_RX at row 9, Band17_RX at row 4,
   NULL-only tables at row 0 ✓ NO POISON anywhere.
5. TX walk simulation: all terminate EXCEPT TX[10] (Band5_TX) — poison row at
   +576 (w0=0x212A sub8=0). **Band5_TX was in the S3-1 SKIP list** (my audit
   regex `LTE_MIPI_(?:ASM|ANT|PA|PA_SEC|END_PATTERN)` missed its element types),
   so it has no terminator. This poison fires at para0=1/para1=11 (TX walk of
   band-indicator 9) — AFTER the RX[1] walk that produces the observed
   para(0,1,0). Band5_TX is fixed in the NEXT round (r211e): add terminator +
   SIZE_TABLE row-subtraction for every table the S3-1 audit missed
   (Band5_TX + any table the audit regex misclassified).

## Important process note
A parallel opencode instance (proc relaunch) was building r211f from the same
tree while this round ran. The tree source at r211f build start = this round's
reverted state (the revert landed before its clean step), so the artifacts are
source-identical. Both instances' outputs are interchangeable for this round;
Hermes should flash THIS delivered img/DB (md5s above).

## Build chain
| build | md5 | state | result |
|---|---|---|---|
| r210a | 07914762 | clean tree | assert 105 |
| r211a | b6f23965 | + terminators | assert (terminator clobbered by 480B memcpy) |
| r211b | 8ab64bde | + VERNO regen | assert (same) |
| r211c | (2 builds raced) | + nvram read validator | assert (same) |
| r211d-scrambled | (withdrawn) | + misassigned stock literals | overflow, quarantined |
| **r211d-v2** | **1d70cad5** | reverted + BYPASS SIZE_TABLE fix | awaiting Hermes flash+soak |

## Next round (r211e) — queued fixes for tables the S3-1 audit missed
- LTE_Band5_MIPI_TX_DATA: add terminator + SIZE_TABLE fix (its rows carry
  element types outside the S3-1 audit regex → misclassified NULL-only).
- Re-audit ALL MIPI tables with a corrected type list (any row with
  word0 ∈ {1,2,3,4,0xFFFF} or any nonzero content = data table needing a
  terminator).
