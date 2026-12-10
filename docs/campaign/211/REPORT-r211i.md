# REPORT-r211i — stale-record fix (VERNO 003) + EVENT-family read validation
2026-11-03 — follows REPORT-r211h.md. Per INBOX 13:02.

## The stale-record mechanism (resolves the r211g/r211h falsifications)

Device-side evidence (this session, READ-ONLY adb logcat from the r211g
assert-loop): the ENTIRE EL1_MIPI family had ALREADY regenerated at **_002**
during the r211c boot (first VERNO-002 build, 11:34) — e.g. CALIBRAT/EL49_002
F:74 R:74 — and every later boot (r211d/e/f/g/h, all compiled VERNO 002)
simply READ those cached _002 files. Therefore:
- the r211g (TPC_EVENT neutering) and r211h (86 PA-row deletion) static
  edits could never reach the MD: the records on disk still carried the
  r211c-era default content (PA rows at TX_EVENT idx 0/1 etc.);
- the working tables = static bytes partially overwritten by the cached
  record copies → the scheduler walked r211c-era PA rows → line 135
  (0,1,3) byte-identical across r211f/g/h;
- onset movements (433s→43.4s→82.4s) = link/timing artifacts, correctly
  deprioritized per INBOX 12:38.

Additional falsification of the "HTC bytes" variant of the hypothesis: the
regen path was traced to the end — every ldi entry's default_value pointer =
nvram_get_eL1_default_value_to_write (0x482AD9 thumb, verified for
EL31/EL3T/EL49/EL52/EL4S/EL6C/EL6I/EL4R in the r211h ELF); no packed-blob
defaults exist for this family; the generator copies the (now clean)
first-branch statics.

## Fix (r211i)

1. interface/service/nvram/nvram_editor_data_item.h (backup .orig-s3i):
   all 106 EL1_MIPI* VERNOs "002" → **"003"** — forces a full re-regeneration
   on the r211i boot, writing CODE_003 records from the CURRENT clean statics
   (r211h state: TX/RX_EVENT = ASM/ANT-only rows, TPC_EVENT = NULL rows).
2. service/nvram/src/nvram_interface.c (backup .orig-s3i): belt+braces
   extension of the read-path hook — nvram_r211i_event_record_valid()
   validates EVENT-family records (RX_EVENT 0x119–0x126, TX_EVENT 0x127–0x134,
   TPC_EVENT 0x135–0x142, BYPASS_TX_EVENT 0x173–0x177, BYPASS_TPC_EVENT
   0x178–0x17C) at 12-byte row stride: elm@0 AND evt_type@6 must both be
   ≤ 2 (the scheduler accepts {TRX_ON=1,TRX_OFF=2}/{ASM=1,ANT=2}; NULL=0 rows
   are skipped by its [row+6]==0 guard). Violations are replaced in-buffer by
   nvram_el1def.c defaults; the read still returns KAL_TRUE. (Initial draft
   had an &&-between-disjoint-ranges bug — caught and fixed pre-build to ||.)

## Build + verification (r211h ELF + .sym, before packing)

- perl make.sh new BUILD_DONE_0, zero errors (r211i_new.log).
- Compiled ltable: EL31/EL52/EL4R/EL6C vernos all **"003"**.
- nvram_external_read_data @0x483230 grew 0xB8 → **0x120**: BOTH hooks
  compiled — DATA guard (sub.w r3,r6,#0x150; size checks; %48 row walk;
  fallback BL nvram_get_eL1_default_value_to_write) AND the new EVENT guard
  (sub.w r3,r6,#0x118 → LID∈[0x119,0x17C] + 12-byte row validation +
  second fallback).
- Data walk audit: 26 tables, 0 offenders. Event tables: 39 file-backed
  scanned, 0 rows with elm/evt_type > 2.
- Delivered: modem-ver-211/r211i.img md5
  a2907a611cff83c6b1ec1d6dd043b5eb (9,000,996 B; payload
  37b91fd62ae0a74000dd9ca97af43419) + paired DB
  6eb84c3e228a930b8ecd3cfd6c75c1f8.

## Flash decision key (Hermes)

FLASH r211i.img + r211i DB (paired), TWRP rm+fresh dd.
- Expected: the boot regenerates ALL EL1_MIPI records at _003 from the clean
  statics (fsd should show EL*_003 reads + create/write ops), and the
  scheduler sees only ASM/ANT/NULL rows → **no assert at all** → radio up →
  measure the S1 signal gap.
- If line 135 STILL fires with (0,1,3): that would falsify the stale-record
  mechanism itself — then the scheduler's input table base must be dumped
  (instrument mipi_sch_trx_subband_evt_data_configure_process @0x1eb1d4 via
  a binary cave, r206c method) — decision key row 3 of INBOX 13:02.
- If a NEW assert line appears: use the wrapper roster (REPORT-r211g.md).
- Rollback anchors: .pre = r206b cbddd922 + stock DB 5353d505; phone on
  r211h (TWRP dd writes straight over).
