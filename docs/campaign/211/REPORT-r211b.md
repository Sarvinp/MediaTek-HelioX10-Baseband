# Round 211b — S3 fix #2: NVRAM eL1-MIPI record invalidation (VERNO bump)

## Deliverables (md5-verified end-to-end, server == local)
| file | size | md5 |
|---|---|---|
| **r211b.img** | 9,002,964 B | **8ab64bdebefcb6bfbd5196ac7bc22c79** |
| **BPLGU DB (r211b — regenerated, differs from r211a's by design: VERNOs feed MDDB)** | 7,930,555 B | **7f7977aa727216402e81946805d7eb60** |

## What changed vs r211a (ONE variable — the S3-2 source fix)
`interface/service/nvram/nvram_editor_data_item.h` (backup `.orig-s3b`):
**75 EL1_MIPI LID VERNOs bumped "000" → "001"** (FEATURE + RX/TX/TPC/PA EVENT+DATA
per-band families 1..14 + all BYPASS families).
Effect (standard MTK NVRAM mechanism, `VER(lid) = lid##_VERNO`, nvram_defs.h:189):
the NVRAM core invalidates the phone's existing eL1-MIPI records (written by the
STOCK modem in HTC's format/geometry) and regenerates them on next boot from
`nvram_get_eL1_default_value_to_write` (service/nvram/src/nvram_el1def.c) — which
zero-fills the record and copies OUR terminated tables.

## Why (the falsification-driven re-analysis — full chain in STATUS.md)
r211a falsified the static-table theory: terminators present yet assert unchanged,
frame invariant across the 2592 B payload delta. Re-RE revealed the REAL population
path (`EPHY_RF_READ_NVRAM_DATA_ALL` @0x1E9DDC, stock REA):
1. reads 11 NVRAM RF-custom LIDs (assert ephy_rf_nvram_data.c:231 on failure);
2. `EPHY_CUSTOM_DynamicInit(Mipi/Bypass)` runtime-fill per-band working tables from
   NVRAM by-band LIDs (LID-1+band) via **blind 300/1820/2400/2880 B memcpys into
   `dest_array[band]`** (`ephy_read_nvram_rf_by_band_data`, libephy.a
   ephy_rf_nvram_data.obj, disasm-verified);
3. the pre-scan then walks those runtime-populated tables — **NOT the static
   templates** (which is why r211a's terminators were clobbered/irrelevant).
The poison = the phone's stock-written HTC-format records misread by our build's
geometry → rows with word0≠0/sub@+8==0 → line-105 assert. Invalidating the records
(regeneration from tree defaults) removes the poison at its source; the r211a
terminators remain in place as defense-in-depth for the regenerated data.

## Verification
- Build: clean + `PERL5LIB=. make.sh new` — BUILD_DONE_0 at 17:50:13.
- BPLGU/MDDB md5 differs from r211a exactly because the bumped VERNOs are compiled
  into the DB — expected and desired (the DB now carries the new versions).
- img packaged with the boot-proven SSSS scheme; md5 re-verified after scp.

## Hermes flash instructions
- Flash BOTH: r211b.img → /system/etc/firmware/modem_1_lwg_n.img AND the r211b DB
  → /system/etc/mddb/ (filename as delivered; chmod 644, chown, sync), reboot.
- EXPECT: no assert loop (if NVRAM-record poisoning was the sole trigger). On first
  boot the eL1-MIPI records regenerate (one-time). Record the signal gap + whether
  gsm.sim.state leaves NOT_READY. Rollback anchors intact.

## Interpretation key for the soak
| outcome | meaning | next |
|---|---|---|
| boot clean, SIM READY | record poisoning WAS the blocker | measure signal gap → S4 |
| boot clean, SIM NOT_READY | runtime band-config (S2.4 lteBandIndArray/EPHY_CUSTOM card detect) still divergent | S2.4 round: dump Set selection state |
| assert line 105 persists | records NOT regenerated (or poison from another layer) | dump the regenerated NVD_DATA records READ-ONLY and parse |
| assert ephy_rf_nvram_data.c:231/267 | NVRAM read failure on our LID set | NVRAM LID table audit |

## Build chain
| build | md5 | change | result |
|---|---|---|---|
| r210a | 07914762 | none (clean tree) | boot-assert 105 |
| r211a | b6f23965 | + table terminators | FAIL-BOOT unchanged (runtime tables, not static) |
| **r211b** | **8ab64bde** | **+ eL1-MIPI NVRAM invalidation (75 VERNOs)** | awaiting Hermes flash+soak |
