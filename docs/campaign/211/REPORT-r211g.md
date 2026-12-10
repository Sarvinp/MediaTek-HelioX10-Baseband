# REPORT-r211g — line-135 (TRx_Event_Type) fix: TPC_SET rows neutered
2026-11-03 — follows REPORT-r211f.md. Per INBOX 12:08.

## Step 1 — the line-135 check, fully decoded (no tree source exists; ELF reconstruction)

ephy_rf_error_check.c is closed (libephy.a). Wrapper hunt in the r211f ELF
(unique per-wrapper line constants, same method as phase-212):

- line 135 = **EPHY_ErrorCheck_TRx_Event_Type** @0x1ec530
  (`movs r2, #135`; roster verified line-by-line: 85 Data_Seq_Type, 92
  SubFreq_Lower_Bound, 99 SubFreq_Upper_Bound, 105 SubFreq_Zero, 111
  SubFreq_Max, 117 TPC_Data_Num, 123 IMM_Data_Num, 129 TPC_ELM_Type, 135
  TRx_Event_Type, 147 TRx_Event_Data_Num, ...).
- Sole caller: **mipi_sch_trx_subband_evt_data_configure_process** @0x1eb1d4
  (runtime MIPI event scheduler, called from the tx_con_table post-process
  paths) — explains the LATE onset (~433s: fires when the MIPI event
  scheduling actually runs, long after boot-time table loads).
- Guard decoded from disasm: `subs r3,#1; cmp r3,#1; bls skip` — the event
  row's TYPE must be 1 (LTE_MIPI_TRX_ON) or 2 (LTE_MIPI_TRX_OFF); anything
  else asserts. Paras: r0 hardcoded 0, r1 = event index + 1, r2 = the
  offending type. Observed (0, 1, 3) ⇒ event index 0, **type 3 =
  LTE_MIPI_TPC_SET** (lte_custom_mipi.h:215).
- TPC_SET rows exist ONLY in the *_TPC_EVENT family of the generic tree
  (main 14-band LTE_BandX_MIPI_TPC_EVENT + BYPASS_TPC_EVENT Set0/1/2; 38
  rows, every one being the first row of its table). The generic tree is
  self-inconsistent: its libephy.a rejects the TPC_SET rows its own
  lte_custom_mipi.c produces. Never exercised on the generic reference
  device; reached now because the VERNO-002 regeneration finally populated
  the TPC_EVENT records with generic content and the scheduler processes
  them at runtime.

## Step 2 — the fix (same cure class: make the generic tables conform to what the closed lib accepts)

lte_custom_mipi.c (backup .orig-s3g = r211f state): ALL 38
`{ LTE_MIPI_PA, {start,stop}, LTE_MIPI_TPC_SET, US2OFFCNT(n) }` rows
file-wide (first + second branch, main + BYPASS Set0/1/2) replaced with the
standard `{ LTE_MIPI_NULL, {0,0}, LTE_MIPI_EVENT_NULL, 0 }` row. TPC MIPI
event programming is sacrificed (RF-side trade-off accepted: boot-first
strategy; the generic build has no signal yet and HTC's own TPC content is
not available to us).

## Build + verification

- perl make.sh new, BUILD_DONE_0, zero errors (r211g_new.log).
- ELF-verified:
  - zero TPC_SET rows remain in source; per-band TPC_EVENT tables now
    compile to .bss (all-zero) — evt_type=0 rows hit the scheduler's
    [row+6]==0 guard which skips the check entirely (decoded at 0x1eb21a).
  - old-row byte pattern sweep across file-backed CACHED_EXTSRAM: 0 hits.
  - all prior fixes intact: RX/TX DATA SIZE_TABLEs == ground truth at the
    relaid-out addresses (0xf27aa1a8 / 0xf279dfcc), EL1_MIPI vernos "002"
    (EL31/EL52/EL5G/EL4R), nvram_external_read_data hook @0x483230 (0xB8).
  - data-table walk audit: 26 tables, 0 offenders (r211f state preserved).
- Payload SHRANK (9,002,132 B total; zero-init folding) — a real content
  change, not a padding artifact.
- Delivered: modem-ver-211/r211g.img md5
  61c5b44448fbdcc24137e3c076553060 + paired DB
  5abc491f656654e93db51d22d86be184.

## Flash decision key (Hermes)

FLASH r211g.img + r211g DB (paired), TWRP dd as established.
- Expected: line-135 assert gone. Possible outcomes:
  1. No assert at all → radio up → SIGNAL GAP measurement (S1) — the campaign's
     actual objective. Watch for r20x 3661119 separately (S4).
  2. Same line 135 with new paras → a non-TPC event family carries another
     rejected type; the para value names it directly.
  3. A DIFFERENT ephy_rf_error_check.c line → the roster above maps each line
     to its check name; decode + fix same-day as done for 105/135.
- Rollback anchors: .pre = r206b cbddd922 + stock DB 5353d505; phone currently
  on r211f (live evidence) — TWRP dd writes straight over.
