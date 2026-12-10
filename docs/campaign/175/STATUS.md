# Round 175 — Status (Oct 21, ~15:00)

## Build artifact
- `modem_r175.img` — pulled from build server, md5 `3c713515840b69433f750a41af78ff21`, 9,018,464 bytes (local hash verified).
- Server copy: `root@172.16.150.217:/root/MediaTek-HelioX10-Baseband/modem_r175.img`.
- Build: FORCE_GEN clean, log `/root/r175_build.log` ends "Done." (14:42 UTC).

## Contents (per modem-ver-174/ROUND175-DECODE.md — read it before touching anything)
- Root cause of :85 AND :387: ported BYPASS_TX_DATA tables lost NULL terminators → composite overrun → type-0 rows → asserts. r174's fix never reached the flashed BIN (source edited 09:20, BIN built 08:10).
- r175: 13/13 tables terminated, 4 RX EVENT tables stock-correct, `IS_MIPI_BYPASS_FEATURE_ENABLE = 1` (intentional — terminated tables make it safe; rogue NVRAM record gone with NVD regen), NO diagnostic NOPs.
- Deliberately excluded: TX event timing deltas, B41 2-entry, B5 6-row (port later only if needed).

## Expected result
:85 green, :387 does not fire. A NEW assert site = next real layer.

## Pending (gated)
1. Phone is USB-offline (idle drop; USB selective suspend now disabled on PC). Needs physical replug — no adb until then.
2. Flash requires user's explicit OK. Flash plan when approved: verify phone present+stock baseline → push r175 to /system/etc/firmware/modem_1_lwg_n.img (stock .bak already on device) → reboot → assert watch (dmesg :85/:387) → registration check → 10-min stability gate.
3. Rollback: stock verified pair in real-phone-backup/firmware/stock_verified_20261021 (md5 60ec997c...).
