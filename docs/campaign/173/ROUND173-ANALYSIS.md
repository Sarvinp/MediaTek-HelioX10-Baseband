# Round 173 — :105 (2,1,0) Analysis and Status

## Phone Status
- **r173f flashed** (md5: d8d84f48). mServiceState=3, no registration, signal 99.
- **Assert**: :105 SubFreq_Zero (freq=0), paras (2, 1, 0), repeating every ~8s.
- **NOT WORKING** for network registration.

---

## VERIFIED FACTS (traced from the actual r173f ELF)

### 1. The assert
Line 105 = `EPHY_ErrorCheck_SubFreq_Zero` — fires when a sub-band frequency = 0.
- para0 = 2
- para1 = 1 (sub-band index 0 + 1 = first sub-band)
- para2 = 0 (always 0 for SubFreq_Zero — hardcoded in wrapper)

### 2. The combine case decode (mipi_combine_data cold path)
`mipi_combine_data` is called with case = the selected DATA row's `mipi_elm_type` (first u16).
- elm_type 1 (ASM), 2 (ANT), 3 (PA) → normal combine handlers (cases 1-3)
- **elm_type 0 (NULL row) → 0-1 = 0xFFFFFFFF > 4 unsigned → cold path → :85**

When the cold path fires, it calls `Data_Seq_Type` (line 85) with the row's data_seq value.

### 3. Bypass feature status
- `IS_MIPI_BYPASS_FEATURE_ENABLE` = **0** in lte_custom_mipi.h (verified)
- `LTE_MIPI_BYPASS_FEATURE_ENABLE` variable = 0 (in .bss = zero-initialized)
- Disabling bypass did NOT fix :85 → bypass is NOT the cause of :85

### 4. LTE DATA tables: ALL CLEAN
- No freq=0 in any non-NULL row (audited all 66 tables)
- No seq=0 in any non-NULL row (audited)
- B1_TX_DATA: 12 valid rows + NULL, pre_scan finds exactly 5 unique freqs ✓

### 5. B38/B41_RX stub tables
- B38_RX: elm@0 = 0 (all-NULL table)
- B41_RX: elm@0 = 0 (all-NULL table)
- These are in the table array that pre_scan walks
- pre_scan stops immediately at elm==0 → they should be safe

### 6. What actually fires :105 (2,1,0)
- para0 = 2 = **the third pre_scan call** (the BYPASS pre_scan call)
- The caller explicitly sets `movs r3, #2` for this call (1ec8ec)
- The gate check: `cmp r3, #1` on LTE_MIPI_BYPASS_FEATURE_ENABLE
- **BUT our compiled value is 0 (verified: symbol is in .bss = zero-init)**
- **Clearing ALL NVRAM dirs did NOT fix it**

### 7. This is a CONTRADICTION
If bypass_enable = 0, the bypass pre_scan loop is gated OFF and should never run.
But :105 with para0=2 persists. This means either:
- The gate is checking a DIFFERENT variable than we think
- OR NVRAM is overwriting the .bss zero AFTER load
- OR there's a code path we haven't identified

---

## HYPOTHESES (NOT VERIFIED)
1. NVRAM load at boot restores bypass=1 from a record we haven't cleared
2. The bypass gate checks a different variable (e.g., from a prebuilt literal pool)
3. The event padding to 25 entries may have created an interaction where the walk
   reaches into the BYPASS tables via the BYPASS pre_scan (slot r5=0-4 in bypass loop)

---

## WHAT MIPI BYPASS DOES
When `LTE_MIPI_BYPASS_FEATURE_ENABLE = 1`:
- The modem runs `EPHY_RF_CheckRFMipiBypassDataTable` (bypass variant of all checks)
- Uses a SEPARATE set of tables: `LTE_MIPI_BYPASS_TX_DATA_TABLE`, `BYPASS_PA_TPC_SECTION_DATA`, etc.
- These bypass tables are for RF front-ends that DON'T support full MIPI control
- The bypass BandIndArray = [40, 38, 41, ...] (different band order than the main path)
- **In our custom build, the bypass tables are stubs/empty → asserts**

With bypass = 0 (stock default):
- The bypass pre_scan, checks, and data paths are ALL SKIPPED
- Only the main LTE tables (TX_DATA, RX_DATA, PA_TPC_SECTION) are checked

---

## SAFEST NEXT STEP

### RECOMMENDED: Restore stock (VERIFIED working)
1. Push stock image: already at `/data/local/tmp/stock_restore.img`
2. Flash: `su -c 'mount -o rw,remount /system && cp /data/local/tmp/stock_restore.img /system/etc/firmware/modem_1_lwg_n.img && chmod 644 /system/etc/firmware/modem_1_lwg_n.img'`
3. Clear CALIBRAT: `su -c 'rm -f /data/nvram/md/NVRAM/CALIBRAT/*'`
4. Reboot
5. Verify: mServiceState=0, signal > 0 (stock-regen cal, 284 records)

### If continuing custom development (OFFLINE, no flash):
The bypass scan (para0=2) runs despite bypass=0. To fix this, we need to determine
WHY the gate check passes. Options:
1. Read the actual value of LTE_MIPI_BYPASS_FEATURE_ENABLE at runtime using
   the modem's memory dump (CCCI debug) or ATCI
2. Binary-patch the bypass gate check: change `cmp r3, #1` to `cmp r3, #0xFF`
   at the ROM offset corresponding to 1ec8d8 in the current build
3. Add NVRAM_EF_EL1_MIPI_BYPASS_FEATURE_LID to the NVRAM clear list

**DO NOT** attempt the UMTS table fixes suggested earlier — the UMTS tables were
verified as stock-identical and are NOT the cause.
