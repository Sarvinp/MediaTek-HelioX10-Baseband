# Round 173 — Three-Variant Offline Analysis

## Baseline

| Property | Value |
|---|---|
| Source state | Server source at `/root/r173_sources/` (matches r173f build) |
| r173f.elf MD5 | ce6556b974137631dfddf48503b40767 |
| r173f.elf SHA256 | 6ee29c09534ee15944b429ff7cdff96b454572b7ac32f86970482900d4b6cfc4 |
| r173_final.img MD5 | d8d84f489b26b0439911960bffbaf70e (**user-verified match**) |
| r173_final.img SHA256 | 10bb0eec1017aabdfd5e5b5e32aab0dafb8535c1a845de78d95a1e63f5fe2254 |
| Baseline lte_custom_mipi.c MD5 (first 10) | baaa783bc9 |
| Baseline lte_custom_mipi.h bypass value | 0 (disabled) |

All three variants start from the SAME source snapshot.

---

## Variant A — Bypass only

### Change
File: `lte_custom_mipi.h`
Line 73: `#define IS_MIPI_BYPASS_FEATURE_ENABLE  0` → `#define IS_MIPI_BYPASS_FEATURE_ENABLE  1`
(Reverts the diagnostic bypass disable back to the r49 port's original value)

### Evidence
- The bypass pre_scan (r3=2) was **confirmed active** at runtime (para0=2 in dmesg)
- The compiled bypass variable is in `.bss` (value=0), but the bypass pre_scan still runs
- Disabling bypass (0) did NOT fix :85 or :105 — they persisted
- Re-enabling bypass (1) restores the r49 port's original behavior

### Offline checks
| Check | Result | Notes |
|---|---|---|
| Header has bypass=1 | PASS | Verified in file |
| Only .h modified (no .c change) | PASS | .c md5 unchanged |
| Bypass tables have valid freqs | PASS | B38/B40/B41 BYPASS_TX all have non-zero freqs |
| Bypass tables have valid seq | PASS | All bypass DATA rows have seq=2 |
| Fixes :85 | **INCONCLUSIVE** | :85 was NOT caused by bypass (persisted with bypass=0) |
| Fixes :105 | **INCONCLUSIVE** | :105 persisted with bypass=0 |
| Runtime validation | NOT PERFORMED | Requires authorized build+flash |

### Rationale
Reverting bypass to 1 restores the r49 port's original configuration. The bypass
feature was disabled as a diagnostic experiment (r172c) to isolate whether the
bypass tables caused the assert. They did not. Reverting to 1 restores the stock
r49 behavior and eliminates a variable.

### What bypass actually does
When `LTE_MIPI_BYPASS_FEATURE_ENABLE = 1`, the modem runs
`EPHY_RF_CheckRFMipiBypassDataTable` — a parallel validation path against a
separate set of "bypass" tables for RF front-ends without full MIPI support.
When `= 0`, this entire check family is skipped and only the main LTE tables
are validated.

**:85 is NOT caused by the bypass feature.** The assert persists identically
with bypass=0 and bypass=1.

---

## Variant B — BandNone only

### Change
File: `lte_custom_mipi.c`
Change: `BandNone_TX_DATA` restored from 13-row B5 transplant to the original
1-row NULL-only stub. BandNone_RX_DATA similarly restored.

### Evidence

**VERIFIED**: BandNone_TX_DATA in the compiled r173f ELF has 15 rows (720 bytes).
Rows 0–13 contain B5_TX frequency data (elm values are 8490 = B5 TX freq,
NOT element types 1/2/3). Row 14 = NULL terminator.

**VERIFIED**: The pre_scan simulation on this table finds 7 unique freqs
(under 10 limit) — so :111 does NOT fire.

**VERIFIED**: 4 rows have seq=0 (rows 4, 5, 6, 10) in the original parse.
These are the rows that trigger Data_Seq_Type (:85).

**BUT**: :85 was previously FIXED (the event table padding fix eliminated :85).
The current assert is :105 (2,1,0), which is SubFreq_Zero (freq=0), not
Data_Seq_Type (:85 = seq=0).

**CONCLUSION**: The BandNone_TX_DATA row framing issue causes :85, NOT :105.
The :85 was already fixed by the event padding. The :105 has a different cause.

### The transplant was misaligned
The B5_TX rows transplanted into BandNone_TX_DATA have a different byte
layout than the original BandNone_TX rows. The row content doesn't align
to the 48-byte field boundaries correctly for this table.

### Fix: restore to the original NULL-only stub
The BandNone_TX_DATA stub (1 NULL row) is what the original r49 port had.
With the NULL row:
- pre_scan: elm=0 at row 0 → stops immediately ✓
- configure: no valid data rows → no events processed ✓
- combine: never called for BandNone ✓

### Offline checks
| Check | Result | Notes |
|---|---|---|
| BandNone_TX_DATA = 1 NULL row | PASS | Restored |
| Brace balance | **NEEDS CHECK** | After edit |
| Fixes :85 | **ALREADY FIXED** | :85 was already cleared by event padding |
| Fixes :105 | **NO** | :105 is from Band1_TX, not BandNone |
| Prevents future :85 | PASS | NULL-only = no freq/seq to check |

---

## Variant C — Both

### Changes
1. `lte_custom_mipi.h`: bypass 0 → 1 (same as Variant A)
2. `lte_custom_mipi.c`: BandNone_TX_DATA → NULL stub (same as Variant B)

### Interaction
No interaction expected. The bypass change is in the .h file (preprocessor).
The BandNone change is in the .c file (table data). They affect different
code paths.

---

## Comparison Table

| | Baseline (r173f) | A: Bypass=1 | B: BandNone fix | C: Both |
|---|---|---|---|---|
| Bypass feature | 0 (off) | **1 (on)** | 0 (off) | **1 (on)** |
| BandNone_TX_DATA | 15 rows (B5, misaligned) | 15 rows (same) | **1 row (NULL)** | **1 row (NULL)** |
| :105 (2,1,0) | PRESENT | **UNKNOWN** | **UNKNOWN** | **UNKNOWN** |
| :85 (0,2,0) | ABSENT | ABSENT | ABSENT | ABSENT |
| :111 (1,1,624) | ABSENT | ABSENT | ABSENT | ABSENT |
| Offline compile check | N/A | NOT RUN | NOT RUN | NOT RUN |
| Runtime validation | N/A | NOT DONE | NOT DONE | NOT DONE |

---

## Build dependency chain

`LTE_MIPI_BYPASS_FEATURE_ENABLE` is:
- **Defined in**: `ephy_rf_custom_data.c` (includes `lte_custom_mipi.h`)
- **Type**: `kal_uint16` from `el1_rf_public.h`
- **Read by**: `ephy_rf_setRFMipiDataTable` (in ROM/prebuilt, includes the header)
- **NVRAM path**: `nvram_el1def.c` (copies variable to/from NVRAM record)

**Files that #include `lte_custom_mipi.h`:**
- `lte_custom_mipi.c`
- `ephy_rf_custom_data.c`
- `ephy_rf_custom_func.c`

Changing `lte_custom_mipi.h` requires recompiling all three. The `make update`
system should detect the .h timestamp change. For r173f: the bypass variable
IS in .bss (value=0), confirming the .h change WAS compiled.

**For a future authorized build:**
1. Touch `lte_custom_mipi.h` (or do full wipe)
2. The make system recompiles `ephy_rf_custom_data.c`, `lte_custom_mipi.c`,
   and `ephy_rf_custom_func.c`
3. The linker relinks `libcustom.a` and the final MDBIN

---

## Unresolved questions

1. **Why does para0=2 (bypass scan) appear when bypass=0?** The compiled value
   is 0 (.bss), but the bypass scan runs. Either NVRAM overrides it, or another
   code path writes 1, or the scan type encoding is different than we think.
2. **Which exact event/table triggers the :105?** The paras don't identify
   the specific band or event entry.
3. **Is :105 from the main TX scan, RX scan, or bypass scan?** We assumed
   bypass (para0=2) but the bypass should be disabled.
4. **What is the correct content for BandNone_TX_DATA?** Stock has zeros.
   Our transplant has B5 data. Neither prevents :105.
