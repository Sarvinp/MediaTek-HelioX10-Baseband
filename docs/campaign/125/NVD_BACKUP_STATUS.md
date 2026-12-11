# NVD Backup COMPLETE — all 134 files, sha256 manifest on PC AND server

## Backup verification (done before any restore)
- 134/134 NVD_DATA files pulled via dd + adb pull
- Each file's sha256 recorded in NVD_DATA_full/MANIFEST.txt (PC)
- Copy also uploaded to build server: tools/htc/nvd_backup_20261005/
- Restore path (verified write test on one file works):
  adb push per-file → su cp → chmod 644 → md5/size check vs manifest

## RESTORE PROCEDURE (for after stock readout, to return to r97 state)
1. Flash custom r97 image (as in all round rollbacks)
2. For each file in MANIFEST.txt:
   adb push NVD_DATA_full/<file> /data/local/tmp/nvd_restore.bin
   adb shell su -c 'cp /data/local/tmp/nvd_restore.bin
        /data/nvram/md/NVRAM/NVD_DATA/<file>'
   adb shell su -c 'chmod 660 /data/nvram/md/NVRAM/NVD_DATA/<file>'
   (owner radio:system preserved by cp -r of dir first)
3. Verify: re-pull each file, sha256 == manifest
4. Reboot; check READY + calibration intact (signal present)

## READY FOR: stock NVD restore → stock image → AT+CIMI capture
