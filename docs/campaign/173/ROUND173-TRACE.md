# Round 173 — :105 (2,1,0) Complete Static Trace

## Symbol addresses (r173f.elf, verified)

| Symbol | Address | Size |
|---|---|---|
| mipi_subfreq_pre_scan | 0x1eb960 | 130 |
| ephy_rf_setRFMipiDataTable | 0x1ec880 | 696 |
| EPHY_ErrorCheck_SubFreq_Zero | 0x1ece1c | 32 |
| EPHY_ErrorCheck_SubFreq_Max | 0x1ece3c | 32 |
| mipi_combine_data | 0x1eb9e4 | 116 |
| mipi_sch_trx_subband_evt_data_configure_process | 0x1ebb5c | 676 |
| LTE_MIPI_BYPASS_FEATURE_ENABLE | 0xf31e1ac6 | 2 |
| LTE_MIPI_ENABLE | 0xf277f140 | 2 |
| LTE_MIPI_TX_DATA_TABLE | 0xf27ad8e0 | 60 |
| LTE_MIPI_RX_DATA_TABLE | 0xf27924bc | 60 |
| LTE_MIPI_BYPASS_TX_DATA_TABLE | 0xf2799114 | 24 |
| LTE_MIPI_BYPASS_BandIndArray | 0xf277f438 | 10 |
| lteBandIndArray | 0xf277f41a | 30 |

---

## 1. THE :105 ASSERT CALL SITE (verified from disassembly)

### 1.1 mipi_subfreq_pre_scan (0x1eb960)

```
entry:
  r4 = r1  (freq collection array)
  r5 = r2  (expected trx / band slot)
  r8 = r3  (scan type: 0=RX, 1=TX, 2=bypass)
  r6 = r0  (data table base pointer)

row loop:
  check [r6] != 0 (elm field)
  for sub_idx = 0..4:
    freq = ldrh [r6 + (sub_idx+1)*8]       ; freq at +8,+16,+24,+32,+40
    if freq == 0:
      SubFreq_Zero(r8, r5)                  ; ← HERE (0x1eb9a8)
    else:
      collect unique freqs
      if unique_count > 10:
        SubFreq_Max(r8, r5)                 ; (0x1eb99e)
  r6 += 48                                  ; next row
  if [r6] != 0: goto loop
  ; else: sort collected freqs, return
```

### 1.2 SubFreq_Zero wrapper (0x1ece1c, size 32)

```
EPHY_ErrorCheck_SubFreq_Zero(arg0, arg1, arg2):
  arg0 → para0   (first param printed)
  arg1 + 1 → para1  (second param printed)
  0 → para2     (third param printed, hardcoded 0)
  line = 105
```

### 1.3 Assert paras decoded

| Assert para | SubFreq_Zero arg | pre_scan register | pre_scan arg # |
|---|---|---|---|
| para0 | arg0 | r8 | arg3 (scan type) |
| para1 | arg1 + 1 | r5 | arg2 (band slot) |
| para2 | 0 (constant) | N/A | N/A |

### 1.4 The observed paras (2, 1, 0)

| Para | Value | Meaning |
|---|---|---|
| para0 = 2 | pre_scan arg3 = 2 = scan type 2 = **BYPASS scan** |
| para1 = 1 | pre_scan arg2 + 1 = 1 → pre_scan arg2 = 0 = bypass loop counter 0 |
| para2 = 0 | SubFreq_Zero always reports 0 (the zero freq) |

---

## 2. THE BYPASS GATE (complete disassembly)

From `ephy_rf_setRFMipiDataTable` (0x1ec880):

```
1ec8d4: 4b86    ldr  r3, [pc, #536]   ; r3 = literal at 0x1ecaf0
                                        ; literal value = 0xf31e1ac6
1ec8d6: 881b    ldrh r3, [r3, #0]     ; r3 = *(u16*)0xf31e1ac6
1ec8d8: 2b01    cmp  r3, #1
1ec8da: d10f    bne  1ec8fc           ; if != 1, SKIP bypass loop
; --- bypass loop starts here ---
1ec8dc: 4e85    ldr  r6, [pc, #532]   ; BYPASS_TX_DATA_TABLE base
1ec8de: 2500    movs r5, #0           ; loop counter = 0
1ec8e0: 4f85    ldr  r7, [pc, #532]   ; bypass subfreq group base
1ec8e2: f04f    mov.w r8, #24         ; collector stride = 24
; bypass loop (r5 = 0..4, 5 iterations):
1ec8e6: mla  r1, r8, r5, r7    ; freq_group = base + 24*slot
1ec8ea: uxth r2, r5            ; band slot
1ec8ec: movs r3, #2            ; scan type = 2 (BYPASS)
1ec8ee: ldr.w r0, [r6, #4]!    ; pre-inc → BYPASS_TX_DATA_TABLE[slot+1]
1ec8f4: bl   pre_scan
1ec8f8: cmp  r5, #5
1ec8fa: bne  1ec8e6
```

The literal at 0x1ecaf0 contains `0xf31e1ac6` = `LTE_MIPI_BYPASS_FEATURE_ENABLE`.

### Gate check verified

The instruction sequence loads the u16 value at the address stored in
`LTE_MIPI_BYPASS_FEATURE_ENABLE` (0xf31e1ac6) and compares it to 1.
If it equals 1, the bypass pre_scan loop runs.
If it does not equal 1, the bypass loop is skipped.

### Compiled value

`LTE_MIPI_BYPASS_FEATURE_ENABLE` is in `.bss` (NOBITS — no file data).
At load time, the memory is zero-filled. **The compiled value = 0.**

### Critical question

If the compiled value is 0, the gate `cmp r3, #1` fails → the bypass
pre_scan is skipped → :105 with para0=2 cannot fire from this code path.

**Yet the runtime shows para0=2.** This means the runtime value at
`LTE_MIPI_BYPASS_FEATURE_ENABLE` is NOT 0.

---

## 3. WHO WRITES TO LTE_MIPI_BYPASS_FEATURE_ENABLE?

### 3.1 All code references (13 literal pool references found)

| # | Approx vaddr | Function containing the reference |
|---|---|---|
| 1 | 0x1e9fc4 | EPHY_RF_READ_NVRAM_DATA_ALL |
| 2 | 0x1eb808 | EPHY_CUSTOM_DynamicInit |
| 3 | 0x1ebdf4 | mipi_sch_tx_con_table_post_process |
| 4 | 0x1ec22c | mipi_imm_bsi_table_post_process |
| 5 | 0x1ec5d8 | mipi_dram_addr_composite |
| 6 | 0x1ec860 | mipi_dram_data_composite |
| 7 | 0x1ecaf0 | ephy_rf_setRFMipiDataTable (the gate we've been analyzing) |
| 8 | 0x1ecc28 | EPHY_RF_CheckRFMipiBypassDataTable |
| 9 | 0x1ed128 | EPHY_RF_CHECK_WIFI_COEXISTENCE_BAND |
| 10 | 0x483844 | nvram_get_eL1_default_value_to_write |

### 3.1.1 NVRAM write path

Function `nvram_get_eL1_default_value_to_write` (at 0x483830) contains the
bypass variable address in its literal pool. This function generates the
NVRAM default value. It copies the current variable value to the NVRAM
record. This is a READ of the variable (to generate the default), not a
write.

### 3.1.2 EPHY_RF_READ_NVRAM_DATA_ALL

This function (at ~0x1e9dd0) references the bypass variable address in its
literal pool. The name suggests it reads NVRAM data and populates variables.
**This function may write to the bypass variable** by loading NVRAM data
into it. If the NVRAM record contains 1 (from a previous boot with bypass=1),
this function would set the variable to 1.

### 3.1.3 EPHY_CUSTOM_DynamicInit

This function also references the bypass variable. It may initialize or
modify the bypass feature during dynamic init.

### 3.1.4 Other references

The remaining references are in table post-process functions, the DRAM
composite function, the bypass check function, and the WiFi coexistence
check. These likely READ the bypass variable to gate their processing,
not write to it.

### 3.5 Who sets bypass_enable = 1? — PARTIALLY ANSWERED

The most likely writer is `EPHY_RF_READ_NVRAM_DATA_ALL`. This function:
1. Has the bypass variable address in its literal pool
2. Is named "READ_NVRAM_DATA_ALL" (suggests it reads NVRAM data)
3. Would set the bypass variable from the NVRAM record value

If the NVRAM record contains 1 (from previous builds when bypass was 1),
this function would set the variable to 1, even after we changed the
compiled default to 0.

---

## 4. BYPASS PRE_SCAN PATH: WHICH TABLE HAS FREQ=0?

### 4.1 The bypass pre_scan walk

The bypass loop calls `pre_scan` 5 times with:
- r0 = BYPASS_TX_DATA_TABLE[slot+1] (pre-incremented pointer)
- r3 = 2 (scan type = bypass)

From the compiled ELF, `LTE_MIPI_BYPASS_TX_DATA_TABLE` contains:
```
[0] = 0xf39a8ee4 (BandNone_BYPASS_TX_DATA, .bss = zeros)
[1] = 0xf2793ff0  → LTE_Band28_MIPI_BYPASS_TX_DATA_Set1 or similar
[2] = 0xf279d934  → LTE_Band40_MIPI_BYPASS_TX_DATA or similar
[3] = 0xf2795404  → LTE_Band41_MIPI_BYPASS_TX_DATA or similar
[4] = 0xf39a8ee4  (.bss = zeros = BandNone)
[5] = 0xf39a8ee4  (.bss = zeros = BandNone)
```

The pre_scan walks the table at r0 with 48-byte stride until elm==0.

### 4.2 Bypass table content

From the compiled ELF (audited in r172):
```
BYPASS_TX_DATA_TABLE[1] → B38_BYPASS_TX_DATA or similar:
  freqs = [25700, 25825, 25950, 26075, 26200] (valid, non-zero)
BYPASS_TX_DATA_TABLE[2] → B40_BYPASS_TX_DATA:
  freqs = [23000, 23250, 23500, 23750, 24000] (valid, non-zero)
BYPASS_TX_DATA_TABLE[3] → B41_BYPASS_TX_DATA:
  freqs = [24960, 25445, 25930, 26415, 26900] (valid, non-zero)
BYPASS_TX_DATA_TABLE[4] → BandNone (.bss zeros) → elm=0 → STOP
BYPASS_TX_DATA_TABLE[5] → BandNone (.bss zeros) → elm=0 → STOP
```

All bypass tables with data have valid, non-zero freqs. No freq=0.

### 4.3 The contradiction

The bypass pre_scan walks bypass tables with valid data. It should NOT
fire SubFreq_Zero. Yet :105 (2,1,0) fires.

**We cannot resolve this contradiction from static analysis alone.**

Possible explanations (all unverified):
1. The bypass pre_scan walks a DIFFERENT table than we identified
2. The runtime table content differs from the ELF (memory corruption)
3. There is an additional pre_scan call we haven't identified
4. The freq=0 comes from a row PAST the NULL terminator (if the NULL
   terminator is missing in the bypass table at runtime)

---

## 5. RESOLVING PARA0=2: ALTERNATIVE INTERPRETATION

### 5.1 Re-examine the pre_scan caller's r3 register

From the configure process caller:
```
1ec8ae: movs r3, #1     ← r3 = 1 for TX scan
1ec8ba: bl pre_scan      ← TX pre_scan

1ec8c0: movs r3, #0     ← r3 = 0 for RX scan
1ec8cc: bl pre_scan      ← RX pre_scan
```

After the RX pre_scan returns, r3 = 0 (set before the call). The pre_scan
function does NOT modify r3 (it saves r8 instead). So r3 = 0 for the next
iteration too.

BUT: looking at the bypass scan call:
```
1ec8ec: movs r3, #2     ← r3 = 2 for BYPASS scan
```

The bypass scan runs 5 iterations (r5=0..4). All 5 have r3=2 → para0=2.

**VERIFIED: para0=2 IS the bypass scan.**

### 5.2 But the bypass scan should be skipped

The bypass gate:
```
1ec8d4: ldr r3, =LTE_MIPI_BYPASS_FEATURE_ENABLE
1ec8d6: ldrh r3, [r3]         ; read value
1ec8d8: cmp r3, #1
1ec8da: bne → skip bypass loop
```

If bypass_enable = 0 (our compiled value), the bypass loop is skipped.
But para0=2 shows the bypass loop IS running.

This means bypass_enable = 1 at runtime.

### 5.3 The NVRAM override hypothesis — EVIDENCE

The function `EPHY_RF_READ_NVRAM_DATA_ALL` references the bypass variable.
This function reads NVRAM data and populates variables. If the NVRAM record
for the bypass feature contains 1, this function sets the variable to 1.

We cleared CALIBRAT, NVD_DATA, NVD_CORE, IMPORTNT. But the bypass NVRAM
record may be in a DIFFERENT NVRAM directory or partition that we did not
clear. The NVRAM system may have multiple storage locations.

**We need to clear ALL NVRAM data to test this hypothesis.** The safest
way is to identify the specific NVRAM record (LID number) for the bypass
feature and clear only that record.

---

## 6. THE BYPASS TABLE THAT CAUSES :85 — TRACE

When the bypass scan (para0=2) fires SubFreq_Zero, the data row selected by
the event has freq=0. The data row = BYPASS_PA_TPC_SECTION_DATA[slot] or
BYPASS_TX_DATA_TABLE[slot], depending on the configure path.

The bypass tables are populated from our custom source:
```
Band38_BYPASS_TX_DATA: valid freqs
Band40_BYPASS_TX_DATA: valid freqs
Band41_BYPASS_TX_DATA: valid freqs
BandNone_BYPASS_TX_DATA: .bss zeros (no data)
```

If the configure processes a BYPASS event for a band whose BYPASS data table
is empty (.bss zeros), the selected row has freq=0 → SubFreq_Zero fires.

The BandNone_BYPASS_TX_DATA is .bss zeros. If the configure process selects
a row from this table (e.g., for a sub-band event that maps to BandNone),
the freq=0 → :105 (para0=2, sub-band slot, freq=0).

**THE FIX: populate BandNone_BYPASS_TX_DATA with valid data rows.**

But wait — if the Bypass feature is disabled (bypass=0), the bypass
pre_scan and configure should not run at all. The fact that they do means
bypass_enable = 1 at runtime.

**THE ROOT CAUSE IS: bypass_enable = 1 at runtime (NVRAM override).**
**THE BYPASS TABLES ARE EMPTY → ANY CHECK ON THEM FINDS freq=0 → :85.**

---

## 7. THE FIX

Two approaches:

### Approach A: Disable the bypass feature at runtime
Clear the NVRAM record for NVRAM_EF_EL1_MIPI_BYPASS_FEATURE_LID.
This forces the default (0) and prevents the bypass path from running.

### Approach B: Populate the bypass tables
Fill BandNone_BYPASS_TX_DATA and other empty bypass tables with valid data
(copied from the main tables). This makes the bypass checks pass.

**Approach A is safer** (bypass = an unused feature; disabling it is correct).
**Approach B is faster** (no NVRAM changes needed, just source changes).

Both can be done simultaneously.

---

## 8. VERIFIED FACTS vs HYPOTHESES

### Verified facts
1. :105 = SubFreq_Zero (freq=0) at line 105
2. paras (2, 1, 0) = (scan_type=2, bypass_slot+1=1, constant=0)
3. scan_type=2 = the BYPASS pre_scan call
4. bypass_slot = 0 = the first bypass iteration
5. LTE_MIPI_BYPASS_FEATURE_ENABLE compiled value = 0 (.bss)
6. The bypass variable is referenced by 13 functions
7. EPHY_RF_READ_NVRAM_DATA_ALL references the bypass variable
8. The bypass tables (B38/B40/B41 BYPASS_TX_DATA) have valid freqs
9. BandNone_BYPASS_TX_DATA is .bss zeros (empty)
10. All 60 LTE DATA tables (matching the audit pattern) have no freq=0 in
    non-NULL rows

### Hypotheses (NOT verified)
1. EPHY_RF_READ_NVRAM_DATA_ALL sets bypass_enable = 1 at runtime
2. The bypass pre_scan walks an empty bypass table and finds freq=0
3. The bypass scan runs on empty BandNone bypass tables

### Missing evidence
1. Runtime value of LTE_MIPI_BYPASS_FEATURE_ENABLE
2. Which bypass table entry the pre_scan is processing when it fires
3. The actual NVRAM record content for the bypass feature
4. Whether clearing the specific NVRAM LID fixes the assert
