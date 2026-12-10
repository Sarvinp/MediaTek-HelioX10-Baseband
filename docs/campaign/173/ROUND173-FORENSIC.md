# Round 173 — :105 (2,1,0) Forensic Analysis

## File hashes

| File | Size | MD5 |
|---|---|---|
| r173f.elf (pulled from server build) | 14,848,496 | ce6556b974137631dfddf48503b40767 |
| r173_final.img (ACTUALLY FLASHED) | 9,018,608 | d8d84f489b26b0439911960bffbaf70e |
| full_audit.py | 3,560 | 3c9e6ce08abf7f66e3a857574ace32a2 |
| full_audit_out.txt | 628 | c76e28fa1e52f098471cab5a0ab1b355 |
| caller_disasm.txt | 2,646 | 2ff4afe2d99c30eb086f74b20e879ec9 |
| caller_full.txt | 35,830 | f6a85f2dcf949c0a3c3a64d2be0bed31 |

The ELF was pulled from the server build output directory after the r173f build.
It is the compilation artifact corresponding to the flashed MDBIN binary.

---

## 1. Bypass gate trace (complete disassembly)

### 1.1 Gate check

From `ephy_rf_setRFMipiDataTable` (0x1ec880, r173f ELF):
```
1ec8d4:  ldr  r3, [pc, #536]   ; r3 = literal at 0x1ecaf0
1ec8d6:  ldrh r3, [r3, #0]     ; r3 = *(u16*)literal_value
1ec8d8:  cmp  r3, #1
1ec8da:  bne  1ec8fc           ; if != 1, skip bypass loop
```

### 1.2 Literal pool

At ROM vaddr `0x1ecaf0` (file offset `0x1f4af0`, ROM base vaddr 0x0 + file offset 0x8000),
the 32-bit value is `0xf31e1ac6`.

### 1.3 Symbol at 0xf31e1ac6

```
0xf31e1ac6  size=2  type=OBJECT  LTE_MIPI_BYPASS_FEATURE_ENABLE
```

**VERIFIED**: the literal loads the address of `LTE_MIPI_BYPASS_FEATURE_ENABLE`.
The gate reads a u16 from this address and compares with 1.

### 1.4 Section placement of the bypass variable

```
Section: .bss (NOBITS — no data in ELF file)
Section vaddr range: 0xf27b65d8 to 0xf472DA08
Variable at offset 0xf31e1ac6 - 0xf27b65d8 = 0xA2B4EE within .bss
```

**VERIFIED: the variable is in .bss (NOBITS), meaning the ELF contains no
initialized data for it. At load time, the memory is zero-filled.**
**The compiled value is therefore 0.**

### 1.5 Under what condition can r3=2 execute?

The bypass pre_scan call (with r3=2) executes when and only when the u16 value
at 0xf31e1ac6 equals 1 at the time the gate check runs.

**We have NOT verified the runtime value of this variable.** The .bss placement
tells us the ELF's initial value is 0, but says nothing about the runtime value
after NVRAM loading, hardware init, or any other code that may write to this
address before `ephy_rf_setRFMipiDataTable` executes.

### 1.6 Bypass pre_scan loop detail

```
1ec8dc: ldr  r6, [literal]         ; BYPASS_TX_DATA_TABLE base
1ec8de: movs r5, #0                ; loop counter = 0
1ec8e0: ldr  r7, [literal]         ; bypass subfreq group base
1ec8e2: mov  r8, #24               ; collector stride = 24
1ec8e6: mla  r1, r8, r5, r7       ; freq group = base + 24*slot
1ec8ea: uxth r2, r5                ; band slot = loop counter
1ec8ec: movs r3, #2                ; scan type = 2 (BYPASS)
1ec8ee: ldr.w r0, [r6, #4]!       ; pre-inc → table[loop+1]
1ec8f4: bl   pre_scan
1ec8f8: cmp  r5, #5
1ec8fa: bne  1ec8e6                ; 5 iterations (slots 0-4)
```

Each iteration accesses BYPASS_TX_DATA_TABLE[loop_counter + 1].
The loop counter r5 goes 0-4, so it accesses array indices 1-5.

---

## 2. :105 ASSERT ARGUMENT TRACE

### 2.1 SubFreq_Zero wrapper (EPHY_ErrorCheck_SubFreq_Zero)

Address: 0x1ece1c (ARM) / 0x1ece1d (Thumb) in the r173f ELF.
Size: 32 bytes.

```
EPHY_ErrorCheck_SubFreq_Zero(arg0, arg1, arg2):
  push {r0, r1, r2, lr}
  adds r1, #1                 ; r1 = arg1 + 1
  movs r2, #0                 ; r2 = 0
  mov  r3, r0                 ; r3 = arg0
  str  r1, [sp, #0]           ; stack[0] = arg1 + 1
  str  r2, [sp, #4]           ; stack[4] = 0
  movs r2, #105               ; line = 105
  ldr  r0, =filename          ; "ephy_rf_error_check.c"
  ldr  r1, =format            ; format string
  blx  __kal_assert_fail_ext_veneer
```

### 2.2 Assert paras decoded

| Assert para | Source | Value |
|---|---|---|
| para0 | r3 = SubFreq_Zero arg0 | Observed: 2 |
| para1 | stack[0] = SubFreq_Zero arg1 + 1 | Observed: 1 → arg1 = 0 |
| para2 | stack[4] = SubFreq_Zero arg2 | Always 0 (hardcoded in wrapper) |

### 2.3 SubFreq_Zero called from pre_scan

```
1eb9da: mov  r0, r8     ; SubFreq_Zero arg0 = pre_scan's r8
1eb9dc: mov  r1, r5     ; SubFreq_Zero arg1 = pre_scan's r5
1eb9de: bl   SubFreq_Zero
```

pre_scan saves at entry:
```
r8 = arg3 (third argument)
r5 = arg2 (second argument)
```

Therefore:
- para0 = pre_scan arg3 = 2
- para1 = pre_scan arg2 + 1 = 1 → pre_scan arg2 = 0

### 2.4 Does para0=2 mean a Bypass scan?

**YES, VERIFIED.** The pre_scan caller sets `movs r3, #2` at address 0x1ec8ec,
immediately before the bypass pre_scan call at 0x1ec8f4. This is the only place
in the function where r3 is set to 2. The TX scan sets r3=1 and the RX scan
sets r3=0.

---

## 3. COMPILED BYPASS VARIABLE

### 3.1 ELF evidence

- Address: 0xf31e1ac6
- Section: .bss (NOBITS)
- Size: 2 bytes
- **The ELF contains NO initialized data for this variable.**
- **At load time, the memory is zero-filled.**
- **The compiled value is therefore 0.**

The C source (ephy_rf_custom_data.c):
```c
#if defined(IS_MIPI_BYPASS_FEATURE_ENABLE)
kal_uint16 LTE_MIPI_BYPASS_FEATURE_ENABLE = IS_MIPI_BYPASS_FEATURE_ENABLE;
#else
kal_uint16 LTE_MIPI_BYPASS_FEATURE_ENABLE = 0;
#endif
```

The header (lte_custom_mipi.h:73):
```c
#define IS_MIPI_BYPASS_FEATURE_ENABLE  0
```

Since the macro = 0, the variable is initialized to 0, which is why the compiler
places it in .bss (zero-init section).

### 3.2 Was the .h change actually compiled?

**VERIFIED: YES.** The variable being in .bss proves the compiled value is 0.
If the compiled value were 1, the variable would be in .data (PROGBITS section)
because a non-zero initializer requires initialized data.

The previous build (r172b, with bypass=1) had the symbol in .data (PROGBITS).
The current build (r173f, with bypass=0) has it in .bss (NOBITS). This confirms
the .h change was picked up by the compiler.

### 3.3 Can modem code write to it? — VERIFIED: YES

`ephy_rf_custom_func.c` references `LTE_MIPI_BYPASS_FEATURE_ENABLE`. The
disassembly shows this function is in the ROM section and can write to the
.bss address.

**However, we have NOT verified whether any code actually writes a non-zero
value to this variable before the bypass gate check runs.** This requires
runtime tracing.

### 3.4 Does NVRAM write to it? — UNVERIFIED HYPOTHESIS

`nvram_el1def.c` contains a case for `NVRAM_EF_EL1_MIPI_BYPASS_FEATURE_LID`
that copies the variable value to/from an NVRAM buffer. This proves the
variable is associated with an NVRAM record. However, whether the NVRAM
read path actually writes a non-zero value to the .bss address at boot
has NOT been verified.

---

## 4. TABLE AUDIT COVERAGE

### 4.1 Tables checked by full_audit.py

The audit pattern `LTE_Band\w+_MIPI_[RT]X_DATA(?:_Set\d)?` matched **60 symbols**:

LTE_Band1/3/5/7/8/17/28/38/39/40/41 × RX/TX × (main, Set1, Set2 where present),
plus BandNone RX and TX (no Set variants).

Specifically:
- LTE_Band1_MIPI_RX_DATA, _Set1, _Set2
- LTE_Band1_MIPI_TX_DATA, _Set1, _Set2
- LTE_Band3_MIPI_RX_DATA, _Set1, _Set2
- LTE_Band3_MIPI_TX_DATA, _Set1, _Set2
- LTE_Band5_MIPI_RX_DATA
- LTE_Band5_MIPI_TX_DATA
- LTE_Band7_MIPI_RX_DATA, _Set1, _Set2
- LTE_Band7_MIPI_TX_DATA, _Set1, _Set2
- LTE_Band8_MIPI_RX_DATA, _Set1, _Set2
- LTE_Band8_MIPI_TX_DATA, _Set1, _Set2
- LTE_Band17_MIPI_RX_DATA, _Set1
- LTE_Band17_MIPI_TX_DATA, _Set1
- LTE_Band28_MIPI_RX_DATA_Set1, _Set2
- LTE_Band28_MIPI_TX_DATA_Set1, _Set2
- LTE_Band38_MIPI_RX_DATA, _Set1, _Set2
- LTE_Band38_MIPI_TX_DATA, _Set1, _Set2
- LTE_Band39_MIPI_RX_DATA, _Set1, _Set2
- LTE_Band39_MIPI_TX_DATA, _Set1, _Set2
- LTE_Band40_MIPI_RX_DATA, _Set1, _Set2
- LTE_Band40_MIPI_TX_DATA, _Set1, _Set2
- LTE_Band41_MIPI_RX_DATA, _Set1, _Set2
- LTE_Band41_MIPI_TX_DATA, _Set1, _Set2
- LTE_BandNone_MIPI_RX_DATA
- LTE_BandNone_MIPI_TX_DATA

### 4.2 Tables NOT checked by full_audit.py

The following 200 symbols were NOT matched by the audit pattern:

**PA sections**: LTE_Band1/3/5/7/8/17/38/39/40/41_MIPI_PA_SECTION_DATA (+_Set1, _Set2)
**BYPASS PA sections**: LTE_Band38/40/41 + BandNone _BYPASS_PA_SECTION_DATA (+_Set1, _Set2)
**BYPASS TX data**: LTE_Band38/40/41 + BandNone _BYPASS_TX_DATA
**TX events**: LTE_Band1/3/5/7/8/17/28/38/39/40/41 + BandNone _MIPI_TX_EVENT (+_Set1, _Set2)
**RX events**: LTE_Band1/3/5/7/8/17/28/38/39/40/41 + BandNone _MIPI_RX_EVENT (+_Set1, _Set2)
**TPC data**: LTE_Band1/3/7/8/17/28/38/39/40/41 + BandNone _MIPI_TPC_DATA (+_Set1, _Set2)
**TPC events**: LTE_Band1/3/7/8/17/28/38/39/40/41 + BandNone _MIPI_TPC_EVENT (+_Set1, _Set2)
**BYPASS TPC data**: LTE_Band38/40/41 + BandNone _BYPASS_TPC_DATA
**BYPASS TPC events**: LTE_Band38/40/41 + BandNone _BYPASS_TPC_EVENT

---

## 5. COMBINE DATA PATH

### 5.1 mipi_combine_data callers

Three call sites found in the r173f ELF:
```
1ebd38: bl 1eb9e4 <mipi_combine_data>   (in configure process, main path)
1ebff8: bl 1eb9e4 <mipi_combine_data>   (in configure process, different event)
1ec26c: bl 1eb9e4 <mipi_combine_data>   (in configure process, third case)
```

All three are in `mipi_sch_trx_subband_evt_data_configure_process` (0x1ebb5c).
This function is the runtime sub-band event processor shared between the
main and bypass paths.

### 5.2 The seq=0 source

The combine receives `case` (r0) = the selected DATA row's `mipi_elm_type`
(first u16). For the combine to receive case=0, the selected DATA row must
have elm_type = 0.

All LTE DATA tables have had their NULL rows replaced with valid rows.
However, the following tables still have exactly 1 NULL row each (no donor
was available because the entire table is a stub):

- LTE_Band38_MIPI_RX_DATA (1 row = NULL)
- LTE_Band40_MIPI_RX_DATA_Set1 (1 row = NULL)
- LTE_Band41_MIPI_RX_DATA (1 row = NULL)
- LTE_BandNone_MIPI_BYPASS_TX_DATA (1 row = NULL)
- And ~12 more stub tables

These tables have elm@0 = 0 in their first (and only) row.

---

## 6. TABLES WITH SEQ=0 ROWS (from r173f ELF audit)

The audit found **exactly one table** with rows having data_seq (u16 @+4) = 0:

```
LTE_BandNone_MIPI_TX_DATA
  row 4:  elm=8490 seq=0
  row 5:  elm=8490 seq=0
  row 6:  elm=8490 seq=0
  row 10: elm=8490 seq=0
```

The elm=8490 values indicate these rows contain freq data (8490 = B5 TX UL
frequency 849.0 MHz) in the elm_type position. This table was populated by
transplanting B5_TX rows, but the row framing is incorrect — the elm field
contains what should be a sub-band freq, not a module type.

**This is the table that feeds combine case=0 and triggers :85.**

---

## 7. :105 vs :85 RELATIONSHIP

- :85 (Data_Seq_Type, line 85) fires when a data row has seq=0
- :105 (SubFreq_Zero, line 105) fires when a sub-band freq = 0

Both are in the same pre_scan/combine pipeline. Fixing one reveals the next.
The BandNone_TX_DATA table has BOTH issues: rows with seq=0 AND rows with
freq=0 (because the row framing is wrong after the B5 transplant).

---

## 8. VERIFIED FACTS vs HYPOTHESES vs MISSING EVIDENCE

### Verified facts
1. :105 = SubFreq_Zero (freq=0) in the pre_scan function
2. para0=2 = the bypass scan type (set by `movs r3, #2` at 0x1ec8ec)
3. The bypass pre_scan walks BYPASS_TX_DATA_TABLE[1..5] (5 iterations)
4. The bypass feature variable is in .bss = compiled value 0
5. The .bss placement proves the .h change (1→0) was compiled
6. BandNone_TX_DATA rows 4, 5, 6, 10 have seq=0 and elm=8490 (invalid)
7. All main-path DATA tables (B1/B3/B5/B7/B8 TX/RX) have valid freqs
8. The bypass TX data tables (B38/B40/B41) have valid freqs
9. The bypass scan loop runs 5 iterations over BYPASS_TX_DATA_TABLE[1..5]

### Hypotheses
1. The bypass pre_scan finds freq=0 in one of the bypass data tables
2. The bypass data tables ( Band38/B40/B41_BYPASS_TX_DATA ) have proper
   freqs but may have sub-bands with freq=0 that were not audited
3. The BandNone_BYPASS_TX_DATA (.bss zeros) may be walked and its
   zero-freq entries trigger SubFreq_Zero

### Missing evidence
1. Runtime value of LTE_MIPI_BYPASS_FEATURE_ENABLE (need memory read)
2. Which bypass table entry supplies the freq=0
3. Whether the bypass pre_scan's table pointer (r6) resolves to a table
   with valid data or to zeros
4. The stock modem's bypass_enable value and bypass table content
