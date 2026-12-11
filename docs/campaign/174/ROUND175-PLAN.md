# ROUND 175 — PLAN & FLASH PROCEDURE

## Image
- `D:\htc-modem\modem-ver-174\r175.img` (9,018,464 B, md5 `3c71351584`)
- Content: bypass=1, 13/13 BYPASS NULL terminators, 4 RX EVENT tables
  stock-correct, NO diagnostic NOPs. Full rationale in ROUND175-DECODE.md.
- Server copy: `/root/MediaTek-HelioX10-Baseband/modem_r175.img`
  (md5 3c713515840b69433f750a41af78ff21)

## Flash procedure (needs explicit user OK — device write)
1. Pre-flash safety (auto, scripted):
   - adb device online, phone registered on IR-MCI (recovery intact)
   - snapshot current `/data/nvram/md/NVRAM` inventory to /sdcard2 (rollback info)
   - push r175.img to /data/local/tmp, verify md5 on device
2. Flash:
   - `su -c 'mount -o rw,remount /system'`
   - backup current: `cp /system/etc/firmware/modem_1_lwg_n.img /system/etc/firmware/modem_1_lwg_n.img.stock_r175bak`
   - `cp /data/local/tmp/r175.img /system/etc/firmware/modem_1_lwg_n.img`
   - verify size 9018464 + md5 on device
   - `su -c 'reboot'`
3. Post-flash gates (scripted, monitor_r175.py):
   - G1 boot_completed (≤120 s)
   - G2 assert watch: no `filename =` lines in dmesg through +10 min
     (modem exceptions print `exception type(5):ASSERT` — any hit = fail)
   - G3 `mServiceState` transition to 0 / Ril Voice Regist 1 / SIM READY
   - G4 stability: uptime > 11 min past registration, zero asserts
4. Pass  → write ROUND175-RESULT.md; next: verify ephy chain clean on logs
   (no :85/:105/:135/:387 anywhere), then CFUN=1 cycle test.
   Fail   → capture dmesg + new assert site (if any), restore stock:
   `cp ...modem_1_lwg_n.img.stock_r175bak → modem_1_lwg_n.img` + reboot
   (recovery path proven: ~2 min to service).

## Rollback assets
- Stock modem md5 `60ec997cf1…` — on-device backup created during flash step.
- NVRAM untouched by this flash; CALIBRAT/NVD state is the known-good
  regenerated set from this morning's recovery.

## Decision needed from user
- APPROVE flash of r175.img (device write + reboot), or HOLD.
