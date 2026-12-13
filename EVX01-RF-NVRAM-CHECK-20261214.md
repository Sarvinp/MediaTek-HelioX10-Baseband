# EVX01 — RF/NVRAM record check (RX Data LID 0x151) and session log — 2026-12-14

## Purpose
Follow-up on the RX Data block write-path finding (`ephy_read_nvram_rf_by_band_data`:
NVRAM record read into a temp buffer, then memcpy to the Band-1 destination
0xF279A88C, 432 B = 9 x 48-byte records; RX Event LID 0x119 -> 0xF2798EF0, 300 B).
Open question: was the zeroed record (index 4, 0-based 3..4) zero in the NVRAM
read data, or was it zeroed later in RAM?

## Inputs (all hash-trackable, on-device reads via su+cat/exec-out)
- Flash #17 EE dump: `MDLog1_2026_1214_011153_EE_ASSERT/MDLog1_2026_1214_011203.bin` (92,842,262 B, EDBGINFO)
- Flash #15 reference EE dump: `MDLog1_2026_1213_221958/MDLog1_2026_1213_221938.bin` (94,226,959 B, EDBGINFO)
- NVRAM trees pulled: `/data/nvram/` root (`AllFile` 440,280 B, `AllMap` 42,320 B),
  `/data/nvram/md/NVRAM/NVD_DATA/` (132 files), `/data/nvram/md/NVRAM/CALIBRAT/` (321 files, 818 KB),
  `NVD_CORE` (2 x 108 B — not RF). Note: `AllFile`/`AllMap` live at the `/data/nvram/`
  root (AP domain), not under `md/NVRAM/`.
- EXTSRAM mapping reused: file offset 0x13B71FC <-> VA 0xF276D000..0xF39AF130.

## Findings

### 1. The 0xF279A88C block is runtime RX context, not the calibration copy
Record maps (nonzero bytes per 48-byte record), flash #17:
`[(0,18),(1,16),(2,16),(3,0),(4,5),(5,15),(6,16),(7,21),(8,16)]`
- Content = frequency/value pairs (`0x5302,0x0c, 0x5398,0x0c, 0x542e,0x0c, 0x54c4,0x0c ...`)
- Same VA in flash #15 has DIFFERENT content (`0100 0300 0200 0b00 1c52...`, nz=81/432,
  records 4..8 fully zero) — a build-independent static copy would be identical.
- Therefore the zeros at records 3..4 there are inactive runtime slots, present in
  #15 as records 4..8, and are NOT evidence of a bad NVRAM read.

### 2. The NVRAM-sourced 9x48 calibration table IS loaded in flash #17
A populated 9x48 table exists in both dumps, shifted between builds
(#15 @0xF279A2AC, #17 @0xF279A3AC, i.e. +0x100 in the #17 layout):
identical populated-record shape `[(2,4),(3,35),(4,19),(5,19),(6,22),(7,19),(8,19)]`.
Match against CALIBRAT candidates: `ULB1_000`/`ULB0_000`/`UL1A_000`/`UL13_000`.../
`EL6J_000`/`EL6I_000` all score **314/432 equal bytes at file offset 48**
(the files share one template payload of 432 B after a 48-byte header).
=> the NVRAM->RAM copy completed under flash #17; the file-side data is populated.

### 3. RX Event block difference is a boot-phase effect
`RX Event @0xF2798EF0`: #15 = populated (nz=22/300, event codes `01 00 00 00 01 00 01 00...`),
#17 = ALL ZERO. Consistent with the flash #17 pre-SIM crash: NVRAM loads (early) ran,
RF/USIM runtime never started. Not a data-source problem.

### 4. NVRAM writes happened during the #17 crash loop
`CALIBRAT/MT0K_006` (466 B) and several NVD_DATA records have mtime 2026-12-14 01:20 —
inside the flash #17 crash-loop window. The modem checkpointed records during the
loop. MT0K_006 itself is fully populated (records 31-33/48 nonzero) and is NOT the
source of the 0xF279A88C block (best cross-match only 121/432).

## Answer to the open question
The record was **not** zero in the NVRAM read data:
- on-disk calibration records are populated;
- the NVRAM-copied 9x48 table is present (matched, 314/432) in the flash #17 RAM;
- the observed zero record lives in the runtime RX context block, whose zeros have a
  counterpart in the #15 dump; the RX Event emptiness is the pre-SIM boot-phase effect.
RAM-side runtime state — not the NVRAM source, not the copy path.

## Session events this thread (flashes #16/#17, DIAG absence)
- r16-diag v3b (extra coverage: SIM_DIAG_DUMP on the two uncovered returns in SIM_CMD
  (@3301 `#ifdef NoT0CTRL` guard and @4069 `is_err` exit), `sim_last_int_g` recorded in
  the interface-0 HISR, `lint=` field added) built clean, flashed #16:
  readback-verified twice (md5 `521fdf23...`).
- Both #16 and #17 (v4-clean, md5 `b61abd67...`) **crash-looped pre-SIM**:
  ~17-18 s/session rotation, zero reset-OK/CMD/DIAG lines; boot phases degraded
  (`md1:3/2/3` -> `1/0/3`). Flash #15's v3 build booted normally (`4/2/2 -> 4/2/3`),
  so the v3b-only changes (global + HISR store + lint format + @4069 dump) are
  implicated, not the syscomp byte (v3 carried it too and booted).
- Syscomp forensic note: trial.syscomp.obj offset 0x185c-d maps to payload 0x6D0551
  (the second stack-field copy), NOT Codex's 0x6D0491; a mispatch there was reverted;
  trial state restored to `e0 0f` (= 4,048 stored = 4,032 alloc). The 4,800-byte r15
  parity is NOT reachable via syscomp — the stack fields at payload 0x6D0491/0x6D0551
  live in the mtk_rel binary region (pcpc.obj/ul1_hs_plus per the link map).
- Phone restored to r15 (md5 `b7c813b3...`), full-file readback verified, boots
  `md1:4/3/3`, SIM NOT_READY (the known r15 stable state).

## Next steps for the second AI
1. Re-bisect v3b pieces (the HISR store vs the @4069 dump vs the global) if the DIAG
   instrument is still wanted; alternatively give up in-firmware instrumentation for
   now and correlate from dumps (this report's method).
2. If the SFI-7 response question is still open, the r16d_a muxraw remains the only
   capture of the exchanges; the DIAG instrument never emitted (returns via the
   uncovered paths) — see the trace-align doc section on the covered/uncovered returns.
3. AllMap/AllFile = AP-domain; the md-internal LID 0x119/0x151 -> file mapping is
   inside the modem binary (not extracted). Structural matching (this report) is the
   practical verification path.
