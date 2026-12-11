# ROUND 181 — FINAL: Stock restored + signal recovered
## Date: Oct 25, 2026 evening

## RESULT: PHONE REGISTERED, BARS WORKING, ZERO ASSERTS ✓✓✓

## Recovery procedure (from modem-ver-173/RECOVERY-2026-10-21.md)
Follow the EXACT same steps whenever the modem NVRAM gets corrupted:

1. Flash original stock: `adb push phone-backup/firmware/modem_1_lwg_n.img`
   → `/system/etc/firmware/modem_1_lwg_n.img` (md5 60ec997c)
2. Fix NVRAM ownership: `chown -R radio:radio /data/nvram/md/NVRAM/*`
3. Delete corrupted NVD records: `rm -f NVD_DATA/* NVD_CORE/* NVD_IMEI/* SWCHANGE*`
   **DO NOT touch CALIBRAT**
4. Reboot → NVRAM daemon regenerates all records → registration returns

## LESSON LEARNED (duplicate mistake)
When stock crashes after custom modem testing, ALWAYS check the recovery
procedure in modem-ver-173/RECOVERY-2026-10-21.md BEFORE trying new fixes.
The NVRAM ownership + NVD deletion procedure was proven twice now.

## Complete root cause chain (final understanding)
```
Custom modem boot → NVRAM read-back loads stale/corrupted records into clean tables
→ table content has wrong shape → walker asserts :135/:85/:92
→ crash loop → NVRAM daemon writes corrupted records (root:sdcard_r ownership)
→ stock also crashes because ccci_fsd can't read NVRAM (EACCES)
→ fix ownership + delete NVD = daemon regenerates clean = phone works
```

## For future custom modem work
Before flashing any custom build:
1. Ensure NVRAM is in clean state (run recovery procedure first)
2. Back up CALIBRAT directory
3. After testing, run recovery procedure again before switching images
