# REPORT-r211h — line-135 root fix: PA(3) elm rows removed from TRX EVENT tables
2026-11-03 — follows REPORT-r211g.md. Evidence chain below closes the check
fully; the r211g "HTC disk bytes" hypothesis (INBOX 12:38) is falsified by
live fsd data (this session, READ-ONLY adb).

## Evidence chain (all tool-verified)

1. Live fsd capture from the r211g assert-loop boot (adb logcat -d, this
   session): the ENTIRE EL1_MIPI family reads as **_002** (EL30..EL6J, every
   record, e.g. CALIBRAT/EL49_002 F:74 R:74) — the VERNO-002 invalidation
   ENGAGED and the records carry OUR defaults (TPC_EVENT rows all-NIL after
   r211g). Hermes' 12:38 hypothesis ("scheduler still fed HTC stock bytes")
   is therefore falsified.
2. TPC_EVENT statics were already .bss zeros in the r211g payload (verified
   pre-flash) yet the assert persisted with IDENTICAL paras → the type-3 row
   comes from neither TPC_EVENT statics nor TPC_EVENT records.
3. By elimination + caller decode: the checked field is the 48-byte-row FIRST
   halfword of the TRX event working tables, and the only remaining source of
   value 3 = **elm type LTE_MIPI_PA (0x0003) rows in the RX/TX_EVENT static
   tables** (regen copies those rows verbatim; SIZE_TABLE bytes).
   - LTE_Band1_MIPI_TX_EVENT row0 = `{ LTE_MIPI_PA, {0,4}, TRX_ON,
     US2OFFCNT(12) }` → para(0, 1, 3) EXACT (event idx 0, value 3).
   - Check context: mipi_sch_trx_subband_evt_data_configure_process accepts
     elm ∈ {1 = LTE_MIPI_ASM, 2 = LTE_MIPI_ANT} only (decoded `subs r3,#1;
     cmp r3,#1; bls skip` at 0x1eb414, r211f ELF).
4. First-branch audit: 18 event tables carry PA rows (RX_EVENT: Band3/5/8/17;
   TX_EVENT: Band1/3/5/7/8/17/38/39/40/41 + BandNone; BYPASS_TX_EVENT:
   Band38/40/41). All PA(3) rows deleted file-wide (86 rows across both
   branches; backup lte_custom_mipi.c.orig-s3h).

## Why the SIZE_TABLEs needed no manual edit

All EVENT-family SIZE_TABLEs are `sizeof(...)` form → they shrink
automatically with the deleted rows. Verified in the r211h ELF: 30
SIZE_TABLE-vs-actual-size checks, **0 mismatches** (RX_EVENT + TX_EVENT,
per-indicator vs per-band symbol sizes).

## Build + verification (r211h ELF + .sym)

- perl make.sh new BUILD_DONE_0, zero errors (only the known benign
  kal_error_str warnings).
- Compiled EVENT tables: 17 file-backed tables scanned at 12 B row stride:
  **0 rows with elm ∉ {0,1,2}** (PA gone; the scheduler guard skips
  elm=0 rows).
- SIZE_TABLEs: RX_EVENT/TX_EVENT per-indicator entries all equal the actual
  (shrunk) table sizes.
- Data-table walk audit: 26 tables, 0 offenders (r211f state preserved).
- EL1_MIPI vernos "002" (EL31/EL52/EL4R spot checks); validation hook
  nvram_external_read_data @0x483230 intact (0xB8, fallback call present).
- Delivered: modem-ver-211/r211h.img md5
  6af8018dfba6dc7ccde995ae963c33bf (9,000,884 B — payload shrank again with
  the 86 removed rows; payload 3689500b5659347d5e8923b4138071a7) + paired DB
  bf09dac605e84f6ef25d03b9d624abc4.

## RF trade-off note

TX/RX TRX-event MIPI sequences now contain no PA-section rows (PA switching
during slot events is not programmed via these tables). PA/TPC section data
still exists via the PA_TPC_SECTION_DATA family (EPHY grp3). This mirrors the
boot-first strategy; once the modem boots and the signal gap is measurable,
PA behavior can be revisited with real RF evidence.

## Flash decision key (Hermes)

FLASH r211h.img + r211h DB (paired), TWRP rm+fresh dd method.
- Expected: line-135 assert gone (no source of type-3 remains anywhere: data
  walk clean, event tables PA-free, TPC_EVENT zero).
- If ANY new assert appears: the kernel prints filename/line/paras — the
  wrapper roster (REPORT-r211g.md) names the check directly; same-day decode
  as done for 105/135.
- If NO assert: radio up → measure the S1 signal gap (CSQ/URCs/registration)
  — the campaign objective; then S4 (3661119 source port).
Rollback anchors: .pre = r206b cbddd922 + stock DB 5353d505; phone currently
on r211g (TWRP dd writes straight over).
