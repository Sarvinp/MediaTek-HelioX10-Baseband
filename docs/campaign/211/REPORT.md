# Round 211a — S3 source fix: MIPI table terminators (boot-assert fix)

## Deliverables (md5-verified end-to-end, server == local)
| file | size | md5 |
|---|---|---|
| **r211a.img** | 9,002,964 B | **b6f239654886d4b0b90e45ed5b8e9567** |
| **BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24** (REQUIRED companion DB per FOUNDATION §3) | 7,930,555 B | **83d124f6b9b891b949b57f7c2043114f** |

## What changed vs r210a (ONE variable — the S3-1 source fix)
`custom/modem/el1_rf/MT6795_LTE_MT6169_CUSTOM/lte_custom_mipi.c`
(backup: `lte_custom_mipi.c.orig-s3`, diff = exactly 54 added rows + 54 comma repairs):
- 54 LTE MIPI data tables (RX/TX/BYPASS, base + Set1 + Set2 variants) received an
  explicit terminator row: `{ LTE_MIPI_NULL, 0, 0, 0, {{0,0,0}×5} }  // S3 terminator`.
- NULL-only tables (BandNone, unused bands) untouched — already self-terminating.
- Root cause fixed (see phase-211-gap-rc/SIM-READY-MAP.md): libephy's boot-time
  `mipi_subfreq_pre_scan` walks table rows with a blind 48 B stride (terminator =
  first u16 == 0); unterminated band tables made the walk run into
  `LTE_Band40_MIPI_BYPASS_PA_SECTION_DATA_Set1` and assert on register row
  word0=0x0070 / sub8=0x0000 (`EPHY_ErrorCheck_SubFreq_Zero`, libephy
  `ephy_rf_error_check.c:105`, paras 0/1/0) — the r210a boot-assert loop that
  killed the modem before SIM init.

## Verification (real tool output)
- Build: `make.sh clean` + `PERL5LIB=. make.sh new` — BUILD_DONE_0 at 17:04:05.
- Binary check: `LTE_Band1_MIPI_RX_DATA` now 480 B = **9 data rows + row9
  word0=0x0000 (TERM)** — walk provably stops at the true table end.
- MDBIN 9,002,664 B md5 `100fb6a723acbb5a72de9325c25e21db` = r210a bin + exactly
  54×48 B (2,592 B) of terminator rows — byte accounting exact.
- img packed with the boot-proven scheme (SSSS header 64 B verbatim + MDBIN +
  236 B trailer verbatim); md5 re-verified after scp.

## Hermes flash instructions (S1.3 repeat, per FOUNDATION §5)
1. Flash BOTH files: img → `/system/etc/firmware/modem_1_lwg_n.img`;
   DB → `/system/etc/mddb/` (keep the DB's filename; chmod 644, chown root:root, sync).
2. Reboot; expect: NO assert loop (watch dmesg `exception type(5)` / `ccci1/ken`);
   then record the SIGNAL GAP with SIM READY into phase-210-signal-audit/gap.md
   (r211a is the fix carrier, not yet the goal build — r212a ports the r206a crash fix).
3. Rollback anchors unchanged (.pre_r211a = cbddd922 r206b / r202b ab0a742c / stock).

## Expected outcomes
- Boot assert GONE (the only change is making the pre-scan terminate cleanly —
  table data bytes otherwise identical to r210a).
- If boot is clean but SIM still NOT_READY → next suspects per SIM-READY-MAP §S2.4
  (runtime band-config state / lteBandIndArray) — but the map's S2.1/S2.2 machinery
  becomes reachable for the first time on a pure source build.

## Build chain
| build | source | md5 | change | result |
|---|---|---|---|---|
| r210a | unmodified tree FULL build | 07914762 | none | boot-assert loop (ephy_rf_error_check.c:105) |
| **r211a** | **tree + 54 MIPI table terminator rows** | **b6f23965** | S3-1 fix | awaiting Hermes flash+soak |
