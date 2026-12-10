# REPORT-r211k — PA-database record invalidation (third-source fix, pre-staged)
2026-11-04 — pre-built during the /system-restore gate so it can be flashed
file-level the moment the phone is restored + re-rooted (zero dead time).

## Mechanism (third source of the line-135 PA(3) row — fully identified)

The line-135 PA(3) row is SYNTHESIZED AT RUNTIME by the libephy scheduler
(mipi_sch_trx_subband_evt_data_configure_process) from the RF PA-CONFIG
records — the 11-record descriptor family @0xf277fb64. Eight of them were
STILL STOCK VERNO 000 HTC bytes through every r211c–r211i boot:
- LID 0x010D EL2T — EL1_BAND_INDICATOR (30 B)
- LID 0x010E EL2U — EL1_RX_PDATABASE (364 B)
- LID 0x010F EL2V — EL1_TX_PDATABASE (252 B)
- LID 0x0110 EL2W — EL1_RF_IO (84 B)
- LID 0x0115–0x0118 EL4N–EL4Q — RXON/TXON/RXOFF/TXOFF BPI offsets (12/16/8/4 B)
They are EL1_*/EL2*-named — the r211c "EL1_MIPI" verno sed never matched
them — so the scheduler kept generating PA-switch event rows (elm =
LTE_MIPI_PA = 3, event idx 0) from HTC's PA database. Statics deletion
(r211h), record regen (r211i), and the EVENT read hook (r211i) were each
correct but incomplete: none touched THIS family.

## Fix

nvram_editor_data_item.h (.orig-s3k backup): the 8 remaining descriptor-
family VERNOs "000" → "001" (EL1_BAND_INDICATOR, EL1_RX_PDATABASE,
EL1_TX_PDATABASE, EL1_RF_IO, EL1_RXON/TXON/RXOFF/TXOFF_BPIOFFSET). The
r211i boot then regenerates these records from OUR generic
ephy_rf_custom_data.c tables (lteBandIndArray, ERF_RX/TX_PDATABASE,
ERF_*_BPIOFFSET — generic MT6795 content, no HTC PA quirks) → no synthesized
PA(3) row → line-135 cannot fire.

Every prior fix retained: S3-1 terminators, S3-3 SIZE_TABLE data-rows-only,
Band5_TX row13 terminator, TPC_EVENT neutering (r211g), EVENT PA-row
deletion (r211h), EL1_MIPI VERNO-003 (r211i), EVENT validation hook +
DATA validation hook @0x483230 (nvram_external_read_data 0x120 B).

## Build + verification

- perl make.sh new, BUILD_DONE_0, zero errors (r211k_new.log).
- Compiled ltable: EL2T/EL2U/EL2V/EL2W/EL4N–EL4Q all "001"; EL30/EL31/EL52/
  EL4R/EL4S all "003" — 13/13 spot checks OK.
- Data walk audit: 26 tables, 0 offenders (unchanged).
- Delivered: modem-ver-211/r211k.img md5
  8cc96e410a83a6d6919681d49830b543 (9,000,996 B; payload
  ff422df31ce263db468ae53e638d8677) + paired DB
  27f0b03299915288af73ae7f6b72aeaa.

## Flash plan (after user runs the RUU restore)

1. User flashes 2PRGIMG.zip in download mode (per INBOX 2026-11-04 18:55
   staged steps) → phone reboots to STOCK 1.10.709.2.
2. Hermes re-roots (Magisk) + re-flashes TWRP if needed.
3. File-level flash r211k.img into /system/etc/firmware/modem_1_lwg_n.img +
   paired DB to /system/etc/mddb/ (the pre-r211j file-level method — NEVER
   raw-partition dd; p42=/system standing rule).
4. Boot: expect NO line-105 and NO line-135. If radio comes up → measure
   the S1 signal gap (campaign objective). Any assert: the dmesg line names
   the check (wrapper roster in REPORT-r211g.md decodes it same-day).
5. r211j.img (cave instrumentation) remains on the shelf — only needed if
   r211k still shows a line-135-class fault, in which case the "code 2 ="
   row-pointer dump identifies the writer.
6. Rollback anchors: stock 1.10.709.2 (post-RUU) is the new clean baseline;
   r206b cbddd922 lineage is no longer the reference.

## RF trade-off note

RX/TX PA-database + RF_IO + BPI offsets revert from HTC M9e-tuned values to
generic MT6795 tables (same boot-first trade-off as every S3 step; RF
re-tuning is a post-boot campaign item).
