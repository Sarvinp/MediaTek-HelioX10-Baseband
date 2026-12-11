# r211k CUSTOM IMG — CHANGE REPORT (what changed vs stock + consequences)
Date: 2026-11-08 | Target build: modem-ver-211/r211k.img (md5 8cc96e410a83a6d6919681d49830b543, 9,000,996 B)
Paired DB: BPLGUInfo...V24.r211k (md5 27f0b03299915288af73ae7f6b72aeaa, 7,930,556 B) — BOTH VERIFIED on PC

## WHAT r211k IS
A FULL SOURCE BUILD of the generic MT6795 MOLY tree (LCSH6795_LWT_L / LWG flavor) with 8 accumulated
fix layers — NOT a patched HTC binary. Differences vs HTC stock therefore fall in two classes:
(A) inherent source-tree-vs-HTC differences, (B) our deliberate defect fixes.

## (A) INHERENT SOURCE-BUILD DIFFERENCES (consequences included)
1. RF/PA configuration = generic MT6795 defaults, NOT HTC M9e factory tuning.
   → Consequence: PA switching/band behavior correct but not HTC-optimized; measured RSSI/registration
     quality may differ from stock until re-tuned. This is the expected "signal gap" surface.
2. Project flavor LCSH6795_LWT_L vs HTC's MT6795_HIMAR LWG_DSDS_CUSTOM → HTC-specific glue absent
   (known from FOUNDATION; this is the campaign's core problem being closed).
3. QUCE queue guard NATIVE in source (NULL/'QUEU'/bounds checks in quce_common.obj).
   → Consequence: the fatal 3661119 data-abort (present in every HTC-binary-based build) cannot occur
     — the guard is upstream source, verified in TASK-5 disassembly (phase-214 S4-conclusion).

## (B) DELIBERATE FIX LAYERS (file → change → consequence)
| # | File | Change | Consequence |
|---|------|--------|-------------|
| 1 | lte_custom_mipi.c (S3-1) | 54 MIPI RX/TX/BYPASS tables given explicit LTE_MIPI_NULL terminator rows | boot walker provably stops; kills line-105 assert (EPHY_ErrorCheck_SubFreq_Zero) |
| 2 | lte_custom_mipi.c SIZE_TABLEs (S3-3/S3-4) | per-family ground-truth sizes (e.g. RX_DATA=1820×15 full NVD record) | NVRAM memcpy copies whole records incl. terminators → walker terminates regardless of record content |
| 3 | lte_custom_mipi.c (r211f) | Band5_TX row13 → LTE_MIPI_NULL (legacy empty-row poison) | line-105 class closed BY CONSTRUCTION; ELF walk audit: 26 file-backed tables, 0 offenders |
| 4 | lte_custom_mipi.c (r211g/h) | 38 TPC_SET rows → EVENT_NULL; 86 PA elm rows deleted from event tables | event-type validation (accepts ASM/ANT only) passes; kills line-135 assert class. TRADE-OFF: TPC MIPI events + TRX-event PA switching sacrificed (boot-first decision) |
| 5 | nvram_editor_data_item.h (r211i/k) | VERNO invalidation: all 106 EL1_MIPI* LIDs → 003; PA-DB descriptors EL2T/EL2U/EL2V/EL2W/EL4N–EL4Q → 001 | phone's stale HTC-format NVRAM records force-regenerated from OUR tables; the third-source PA(3) row (synthesized by libephy scheduler from HTC PA-DB bytes) eliminated. TRADE-OFF: HTC PA calibration records replaced by generic defaults |
| 6 | nvram_interface.c (r211c/i hooks) | DATA-family record validator (LIDs 0x151–0x171) + EVENT-family validator (0x119–0x142, 0x173–0x17C) with defaults fallback | any malformed/mismatched-format NVRAM record falls back to clean defaults instead of poisoning the walker — format-mismatch class structurally closed |

## CONSEQUENCES — SUMMARY
Expected POSITIVE:
- Boots clean: both assert classes (line-105, line-135) closed by construction + walk audits 0 offenders.
- No 3661119: native source guard (unlike all HTC-binary builds).
- SIM stack reaches READY: this is the designed behavior of the generic source tree.
Expected TRADE-OFFS (known, accepted boot-first):
- RF performance generic until tuned (PA calibration = MT6795 defaults).
- TPC/PA MIPI events disabled.
Unknown (this flash measures it): actual signal quality vs stock — the S1 gap test.

## VERDICT LOGIC (mechanical, per campaign decision keys)
- Boot clean + SIM READY + CSQ > 0 → S1 signal-gap measurement; END CONDITION in reach.
- Boot clean + SIM NOT_READY → next suspect = S2.4 runtime band config / RILD-URC wiring (documented
  in SIM-READY-MAP). NOTE: current device ALSO shows NOT_READY on restored stock — so the r211k
  verdict must be compared against THIS stock baseline, and a shared stock-NOT_READY would point at
  device-side NVRAM/calibration state (wipes) rather than the build.
- Any assert → dmesg prints filename/line → decode via REPORT-r211g.md roster directly.
- 3661119 appears → unexpected (native guard); would trigger S4 port review.

## ROLLBACK
Current on-disk stock pair verified by Hermes: modem img 60ec997c + stock HTW DB — backed up to /sdcard
+ PC before flashing r211k; restore = same file-level path (su remount + dd + md5 readback).

## FLASH PLAN (on "go")
1. Backup: cp /system/etc/firmware/modem_1_lwg_n.img + DB to /sdcard + pull to PC (rollback anchor).
2. Push r211k.img + DB to /sdcard; md5 verify on device.
3. su remount rw → rm targets → dd img+DB into place → md5 readback BOTH == declared.
4. sync, reboot; onset-aware verdict window (~10 min dmesg watch + SIM/CSQ polling).
