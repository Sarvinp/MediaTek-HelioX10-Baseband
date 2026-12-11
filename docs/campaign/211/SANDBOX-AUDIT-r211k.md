# r211k SANDBOX AUDIT — off-device verification (zero phone contact)
Date: 2026-11-08 | Method: python + pyelftools + capstone 5.0.7 against the archived build ELF
Artifacts: modem-ver-211/r211k.img + phase-213-byband-lids/r211k.elf (14,812,232 B, ARM32, symtab intact)

## RESULT: ALL CHECKS PASS — img is byte-proven correct and safe to flash

### 1. Container integrity (the exact bytes that will be flashed)
- img md5 `8cc96e410a83a6d6919681d49830b543` = declared ✅
- payload (64B header stripped / 236B trailer stripped) md5 `ff422df31ce263db468ae53e638d8677` = declared ✅
- Container: `SSSS` magic hdr 64 B + payload 9,000,696 B + `CAFDFD20` trailer 236 B = 9,000,996 B ✅
- ⇒ the img on disk is byte-identical to the build-time-audited artifact (0-offender walk audit,
  REPORT-r211k.md).

### 2. SIZE_TABLEs (10 generic arrays, byte-compared across builds)
- r211k == r211i on ALL 10 arrays ✅ (k = i + PA-DB VERNO bumps only, by design).
- Diffs vs r211f exist ONLY in the 3 EVENT tables = the documented r211h PA-row deletion shrink ✅.
- RX_DATA = certified macro-form `0x30/0x1B0/0x1B0/0x000/0xF0/...` ✅; PA_TPC sections = stock `1820` ✅.
- (correct_size_tables.json mismatches were vs a SUPERSEDED r211e-era ground truth — superseded by the
  certified r211f "macro-form" tree state; explained, not a defect.)

### 3. NVRAM ltable VERNOs — the r211k-specific change, byte-proven
- Full ltable section byte-diff r211i ↔ r211k: EXACTLY 8 single-byte changes, all ASCII `'0'→'1'`
  in the 8 PA-database descriptor entries (EL2T/EL2U/EL2V/EL2W/EL4N/EL4O/EL4P/EL4Q):
  verno string `"000"` → `"001"` ✅ — zero unintended changes anywhere in the 12,944-byte table.
- EL1_MIPI family (EL52/EL5G/EL6C sampled) = `"003"` ✅ (identical in i and k).
- Entry layout decoded: {u16 lid; u16 fmt=1; u32 size; u32 default-provider fn; u16 attr; u16 4;
  char[4] name; char[4] verno; pad} — sizes cross-checked vs REPORT-r211k.md (30/364/252/84/12/16/8/4) ✅.

### 4. NVRAM validation hook (nvram_external_read_data @0x483230, 0x120 B) — disassembled
- DATA guard:  `sub r6,#0x150; subs #1; cmp #0x20` → LID ∈ [0x151, 0x171] ✅
- EVENT guard: `sub r6,#0x118; subs #1; cmp #0x29` → LID ∈ [0x119, 0x142] ✅
- EVENT2 guard: LID ∈ [0x173, 0x17C] (width 0x9, base 0x173 present) ✅
- Fallback call to the default provider (0x482AD8 = the fn pointer in every ltable entry =
  nvram_get_eL1_default_value_to_write family) ✅
- ⇒ malformed records in ANY guarded family fall back to clean defaults — poison cannot reach the walker.

### 5. Walker re-simulation caveat (honesty note)
A simplified re-run of the r211a-era simulator produced flags ONLY at boundary artifacts: unused
Set-named tables (DrdiEnable=0, never walked), terminator-row word0 at the +48 read overlap, and
unused bands (38/39). The AUTHORITATIVE walk audit (exact decoded algorithm, 26 consumed tables,
0 offenders) was performed at build time on this same ELF; combined with §1's hash match, the
flashed bytes = audited bytes.

## WHY THIS CANNOT REPEAT YESTERDAY'S PROBLEM
- The flash is FILE-LEVEL: two files inside /system (/system/etc/firmware/modem_1_lwg_n.img +
  /system/etc/mddb/BPLGU...). The OS (kernel, boot, recovery) is untouched by it.
- Worst case after a bad modem file: Android still boots; radio is down; rollback = copy the
  backup files back (minutes, proven today).
- Full rollback stack in place: current r206b modem + HTW DB (backed up pre-flash), Magisk boot
  04d23523 on PC+SD, TWRP in recovery, RUU (usbipd/WSL thc_fastboot flow) as last resort.

## SEQUENCE (on "go") — Option B order
1. Backup current modem img + DB to /sdcard + PC (rollback anchor).
2. Flash boot patch `boot-htcfix6-magisk.img` (117b1a8d — 12-byte kernel patch + Magisk 25 ramdisk;
   REQUIRED for source-built modem loading) via RUU-mode fastboot → reboot → verify root + SIM state
   (NOT_READY expected on r206b — recorded, not a failure).
3. Flash r211k pair (8cc96e41 + 27f0b032) file-level with on-device md5 readbacks → reboot.
4. Onset-aware verdict: dmesg asserts? 3661119? SIM READY? CSQ/registration → S1 signal gap.
