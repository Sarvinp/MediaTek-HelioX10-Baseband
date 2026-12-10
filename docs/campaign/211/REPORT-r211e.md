# REPORT-r211e — corrected superset build (r211d SIZE_TABLE regression fixed)
2026-11-03 — follows REPORT-r211c.md. Same folder (modem-ver-211), same campaign.

## What happened between r211c and r211e

A concurrent opencode session executed the same INBOX 10:47 directive in
parallel and delivered its own r211c (md5 df48da2b, SIZE_TABLE-only change),
which Hermes flashed and verdicted FAIL at 11:10 (INBOX 11:10, hypotheses A/B).
This session's r211c (9eedc7c3, delivered 11:05) already contained BOTH that
SIZE_TABLE fix (tree-built at 18:56 after the 10:39 S3-3 macro edit) AND the
VERNO-002 x106 bump + the nvram_external_read_data validation fallback.

At 19:09 (server) the concurrent session replaced its macro-form SIZE_TABLE
edit with hardcoded literals and rebuilt r211d (BUILD_DONE_0 19:15, delivered
11:16 local). Verification of the r211d ELF showed the literal blocks were
misassigned: first-branch LTE_MIPI_RX_DATA_SIZE_TABLE @0xf2792444 compiled to
0x71C x15 (the PA_TPC values) and LTE_MIPI_TX_DATA_SIZE_TABLE @0xf279f094 to
the RX values with zeros replaced by 0x030. Consequence: nvram_el1def.c
regeneration AND the ephy read/write per-band memcpy sizes would be wrong for
RX/TX DATA — the default records themselves would contain mid-record zero
slots, which the nvram read-path fallback cannot repair (it substitutes the
same generator output). r211d was therefore poisoned; a STATUS warning was
posted 11:17 before any r211d flash.

## r211e = the corrected superset

Source state at build time (all backups in place):
- lte_custom_mipi.c: S3-1 terminators (r211a) + S3-3 SIZE_TABLE data-rows-only
  with CORRECT literal values (this session's fix; backup .orig-s3e = the
  scrambled state). Changed exactly two blocks in the
  `#if IS_MIPI_FRONT_END_ENABLE` branch:
  - LTE_MIPI_RX_DATA_SIZE_TABLE -> 0x030, 0x1B0, 0x1B0, 0x000, 0x0F0, 0x000,
    0x1B0, 0x000, 0x000, 0x1B0, 0x1B0, 0x000, 0x000, 0x000, 0x000
  - LTE_MIPI_TX_DATA_SIZE_TABLE -> 0x030, 0x240, 0x240, 0x240, 0x1B0, 0x270,
    0x240, 0x240, 0x0F0, 0x240, 0x240, 0x000, 0x000, 0x000, 0x000
  (both = the 18:56 ELF's verified macro-form compilation; the #else
  MIPI-disabled fallback branch left untouched)
- nvram_editor_data_item.h: VERNO "002" for all 106 EL1_MIPI* LIDs (.orig-s3c)
- nvram_interface.c: nvram_r211c_mipi_data_record_valid() + default fallback
  in nvram_external_read_data for LIDs 0x0151..0x0171 (.orig-s3c)

## Build + verification

- perl make.sh new, BUILD_DONE_0 19:27:44, zero errors (r211e_new.log).
- ELF-verified (arm-none-eabi-objdump/readelf + python):
  - ALL SIX consumer SIZE_TABLEs equal the ground-truth values (RX_DATA,
    TX_DATA, PA_TPC, RX_EVENT, TX_EVENT, TPC_EVENT) — RESULT ALL-OK.
  - Compiled ltable: EL31/EL52/EL5G/EL6I/EL4R vernos all "002".
  - nvram_external_read_data @0x483230 size 0xB8 with the validation hook
    (LID range guard sub.w r3,r7,#0x150; size==ldi->size; <=0xFFFF; %48;
    row walk; fallback BL nvram_get_eL1_default_value_to_write @0x482ad8).
- Delivered: modem-ver-211/r211e.img md5 e568fc9a6e4b134ee6e4dca0de57d800
  (9,003,044 B = hdr64 + payload 8576029ed5fe8f5da27933cad15f9590 9,002,744 B
  + trailer236; hdr/trailer byte-identical to the boot-proven container) +
  paired DB md5 66a6f8069cf231a2cf71f9dc4da68d3f (7,930,556 B).
- Payload-level: hook prologue 2de9ff41 @payload 0x483230; guard bytes
  f5a7 73a8 3b01 b29b 2b20 confirmed in the img.

## Flash decision key for Hermes

1. FLASH r211e.img + r211e DB (paired). Do NOT flash r211d (delivered 11:16,
   poisoned SIZE_TABLEs). r211c 9eedc7c3 is also valid but r211e supersedes it.
2. Expected: no ephy_rf_error_check.c line-105 assert; radio up; fsd CMPT log
   shows CALIBRAT/EL52_002 / EL5G_002 / EL31_002 ... reads with early-boot
   create/write ops (regeneration from defaults).
3. If the assert STILL appears (any band index): capture dmesg + logcat; the
   next round (r211f) adds walk-entry instrumentation per INBOX 11:10(B) —
   design sketched in phase-213-byband-lids/LID-MAP-AND-FIX.md.
4. Rollback anchors: .pre = r206b cbddd922 img + stock DB 5353d505.
