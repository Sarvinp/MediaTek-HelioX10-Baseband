# r206c — data-abort FAR reporter (modem-ver-208)

## Base and provenance
- Base: `modem-ver-207/r206b.img` md5 `cbddd922ef5e8ceb5d7ddba6e47a0943`
  (phone's current baseline; runtime 3661119 reproducible ~3.9s per loop).
- Product: `modem-ver-208/r206c.img` md5 **`f8d7c02941d07b74591148dbe45af50a`**,
  9,003,520 B, byte-diff vs r206b = **27 bytes** in exactly two regions:
  - VA 0x30..0x33 (vector literal pool, data-abort entry word)
  - VA 0x30D78..0x30D8F (24-byte cave inside the soak-proven dead body
    UL1D_MIPI_MetaBsiDebug, after r206b's marker cave + literal end at 0x30D78)

## Context (phase-212, ATTRIBUTION.md)
r206b's 881/882/883 markers were silent in every crash loop => the queue is
sane at QUCE entry on every crash => fault deeper in the QUC engine. Phase-212
proved the CCCI1-DUMP words in every prior round are the STATIC vector-literal
pool ("Dump MD image memory") — a real runtime FAR has never been observed.
r206c observes it for the first time.

## Patch
1. Vector literal pool word @VA 0x30: `0x00517C9D` (stock Data_Abort_ISR
   0x517C9C|1) → `0x00030D79` (cave|1). All seven sibling pool words asserted
   unchanged.
2. Cave (ABT-mode entry):
```
0x30D78: 30b4       push {r4, r5}
0x30D7A: mrc p15,0,r4,c6,c0,0   ; FAR
0x30D7E: mrc p15,0,r5,c5,c0,0   ; DFSR
0x30D82: mov r0, r4             ; fatal code = FAR
0x30D84: mov r1, r5             ; fatal info = DFSR
0x30D86: bl  0x37D3D8           ; kal_fatal_error_handler_int (AP-visible channel)
0x30D8A: pop {r4, r5}           ; fallback only
0x30D8C: b.w 0x517C9C           ; stock Data_Abort_ISR
```
No other byte changed. All r205b/r206a/r206b invariant bytes re-asserted before
and after the write (do_send hooks 0x37DD2A/0x37DD34, guards 0x30B9E/0x30BBE/
0x30B80/0x37E5E0, dispatcher 0x38B26C/0x30B3A, splice 0x3E7C2C, sentinels
0x6D0DAC, r206b QUCE hook 0x482964 + literal 0x30D74).

## Why this is safe
- Aborts never occur in normal operation in this system; stock abort handling
  is terminal (fatal + reset). Redirecting the vector only changes WHO records
  the fault, and only for data aborts.
- kal_fatal_error_handler_int (0x37D3D8) is the same channel r206b proved
  AP-visible (kernel prints "code 2 = <code>").

## Interpretation key for the soak (Hermes)
| observation | meaning | next step |
|---|---|---|
| `code 2 = <large decimal>` (≠ 3661119/881..883, plausibly ≥ 2^24) | fault IS a data abort; code = **FAR** (hex it!) | r206d instruments the object at FAR |
| 3661119 persists, no FAR code | crash is NOT a data abort (software assert / other exception) | r206d hooks prefetch-abort/undef + assert machinery |
| boot loop with NO fatal codes at all | cave broke boot | revert to `.pre_r206c` (= r206b cbddd922) |

## Flash protocol (Hermes-only, as always)
- Suggested anchor name: `.pre_r206c` (copy of current cbddd922 img).
- Expect md5 readback f8d7c02941d07b74591148dbe45af50a.
- Soak: READ-ONLY adb; capture dmesg fatal lines each cycle (~3.9s cadence).

## S3 note (source line, next round r212a)
The boot assert of the fresh source build is FULLY attributed (phase-212):
`mipi_subfreq_pre_scan` (libephy) walks tables that boot-time init rebuilds from
NVRAM (`UL1D_MIPI_StoreNvramDataToMipiRxDataTable`, `EPHY_RF_READ_NVRAM_DATA_ALL`,
`ephy_write_nvram_rf_by_band_data`); both r210a/r211a ran the stock MDDB/NVRAM,
so the rebuild is byte-invariant to lte_custom_mipi.c content. Static-table
terminators cannot fix it. r212a must instead populate valid RF-MIPI-by-band
NVRAM defaults in the tree (or bypass the NVRAM overwrite for the generic
variant). Detailed evidence: phase-212-assert-reattrib/ATTRIBUTION.md.
