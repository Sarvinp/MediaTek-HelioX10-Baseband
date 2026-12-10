# r212a FLASH LOG — Hermes AUTO-FLASH execution 2026-11-07 (~08:0x PST)
Trigger: stock restored (RUU 088a925e) -> re-root COMPLETE (STATUS 08:04) -> R211K preconditions MET -> standing AUTO-FLASH approval = GO.
Candidate: r212a.img d35bef0573b7a17560d1cfbbb9a7580c + DB da34c637e2b5bf346735ed2b20f579db (md5-verified on PC this sweep).
Method: R211K Path B via TWRP 3.0.2-1 (recovery partition restored 08:04). Script flash_and_boot.sh run in DRY-RUN for the record only (P3 wc -l and md5 tooling incompatible with stock toolbox - execution done manually with identical steps + TWRP busybox md5 gates).

## S1 STOCK BASELINE (pre-flash, stock baseband 1.1506V24P59.2508.1112_HTW)
- gsm.sim.state = READY (07:52 probe)
- fingerprint htc/himaruhl_00709/htc_himaruhl:5.0.2/LRX22G/673687.2:user/release-keys

## S1 baseline detail (live capture 08:0x)
- gsm.operator.numeric=43211 alpha=IR-MCI network=LTE voice regist=1
- mSignalStrength: 11 42 -120 -160 -7 0 -1 99 -98 -14 (live RSSI present)
- /system/etc/mddb contains 1 BPLGU file (target dir present)

## DRY-RUN RECORD (flash_and_boot.sh --path-b, plan only, no device contact)
```
=====================================================================
phase-250 flash_and_boot.sh — MODE: DRY-RUN   path: b
LAWS: FILE-LEVEL writes only (never raw-dd a partition); rm + fresh dd
ALWAYS; md5 readback gate BEFORE reboot; opencode never flashes.
artifacts: D:/htc-modem/modem-ver-212/r212a.img
           D:/htc-modem/modem-ver-212/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24.r212a
dest img:  /system/etc/firmware/modem_1_lwg_n.img
dest DB:   /system/etc/mddb/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24
staged on device at: /sdcard/
expected md5 img: d35bef0573b7a17560d1cfbbb9a7580c
expected md5 DB : da34c637e2b5bf346735ed2b20f579db

== [DRY-RUN] STEP: P1 device enumerated
$ adb devices

== [DRY-RUN] STEP: P2a shell sanity (broken-/system signature check)
$ adb shell getprop ro.build.version.incremental

== [DRY-RUN] STEP: P4 root available (uid=0)
$ adb shell su -c 'id'

== [DRY-RUN] STEP: P3 /system POPULATED >10 entries (incident rule)
$ adb shell su -c 'ls /system | wc -l'   # PASS if > 10

== [DRY-RUN] STEP: P5 local md5 of img (expect d35bef0573b7a17560d1cfbbb9a7580c)
$ md5sum "D:/htc-modem/modem-ver-212/r212a.img"   # expect d35bef0573b7a17560d1cfbbb9a7580c

== [DRY-RUN] STEP: P5 local md5 of DB (expect da34c637e2b5bf346735ed2b20f579db)
$ md5sum "D:/htc-modem/modem-ver-212/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24.r212a"    # expect da34c637e2b5bf346735ed2b20f579db

== [DRY-RUN] STEP: P6 pairing integrity: img+DB delivered as ONE pair; NEVER mix pairs
$ echo 'pair: img=D:/htc-modem/modem-ver-212/r212a.img db=D:/htc-modem/modem-ver-212/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24.r212a (same build tag required)'

== [DRY-RUN] STEP: B0 mount /system rw inside TWRP
$ adb shell mount /system || adb shell twrp mount /system; adb shell mount -o rw,remount /dev/block/platform/11230000.MSDC0/by-name/system /system || adb shell mount -o rw,remount /dev/block/mmcblk0p42 /system || true

== [DRY-RUN] STEP: B0b verify /system rw
$ adb shell mount | grep -E " /system "

== [DRY-RUN] STEP: B1 stage artifacts (push to .new next to the FILE targets)
$ adb push "D:/htc-modem/modem-ver-212/r212a.img" /system/etc/firmware/modem_1_lwg_n.img.new && adb push "D:/htc-modem/modem-ver-212/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24.r212a" /system/etc/mddb/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24.new

== [DRY-RUN] STEP: B2 rm + fresh dd #1 — modem img (FILE path only)
$ adb shell rm -f /system/etc/firmware/modem_1_lwg_n.img && adb shell dd if=/system/etc/firmware/modem_1_lwg_n.img.new of=/system/etc/firmware/modem_1_lwg_n.img bs=1M && adb shell rm -f /system/etc/firmware/modem_1_lwg_n.img.new

== [DRY-RUN] STEP: B3 rm + fresh dd #2 — BPLGU DB (FILE path only)
$ adb shell rm -f /system/etc/mddb/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24 && adb shell dd if=/system/etc/mddb/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24.new of=/system/etc/mddb/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24 bs=1M && adb shell rm -f /system/etc/mddb/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24.new

== [DRY-RUN] STEP: B4 md5 readback img (TWRP busybox; MISMATCH = re-dd, never proceed)
$ adb shell busybox md5sum /system/etc/firmware/modem_1_lwg_n.img 2>/dev/null || adb shell md5sum /system/etc/firmware/modem_1_lwg_n.img   # expect d35bef0573b7a17560d1cfbbb9a7580c

== [DRY-RUN] STEP: B4 md5 readback DB (TWRP busybox)
$ adb shell busybox md5sum /system/etc/mddb/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24 2>/dev/null || adb shell md5sum /system/etc/mddb/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24    # expect da34c637e2b5bf346735ed2b20f579db

== [DRY-RUN] STEP: B4b md5 gate decision (abort if either hash != expected)
$ read_hash=$(adb shell busybox md5sum /system/etc/firmware/modem_1_lwg_n.img 2>/dev/null || adb shell md5sum /system/etc/firmware/modem_1_lwg_n.img | awk '{print $1}'); [ "$read_hash" = "d35bef0573b7a17560d1cfbbb9a7580c" ] || { echo 'IMG MISMATCH'; exit 5; }; read_hash_db=$(adb shell busybox md5sum /system/etc/mddb/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24 2>/dev/null || adb shell md5sum /system/etc/mddb/BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24 | awk '{print $1}'); [ "$read_hash_db" = "da34c637e2b5bf346735ed2b20f579db" ] || { echo 'DB MISMATCH'; exit 5; }

== [DRY-RUN] STEP: B5 flush
$ adb shell sync

```
(dry-run plan captured verbatim; P3 wc -l + md5 tooling noted as stock-incompatible => executed manually below with TWRP busybox)
## LIVE PATH B EXECUTION

=== rebooting to TWRP (recovery partition, restored 08:04) ===
== B0 mount /system ==
/dev/block/mmcblk0p42 on /system type ext4 (rw,seclabel,relatime,data=ordered)

== population sanity (P3, incident rule) ==
277

20

-rw-r--r--    1 root     root       9248164 Dec 15  2015 /system/etc/firmware/modem_1_lwg_n.img

== B1 stage artifacts ==

## ATTEMPT-1 ABORTED PRE-WRITE (~08:14-08:19)
- TWRP reached, /system mounted rw, P3 population PASS (277 in /system/bin).
- B1 pushes FAILED: device churned to fastboot mid-push (user actively handling device: RUU-era usbipd/HOSD flows observed).
- fastboot reboot FAILED (USB link flap "Too many links"); device then left USB (1-14 gone) at 08:16-08:19.
- NO dd executed. NO file removed. /system UNTOUCHED. Candidate artifacts intact on PC.
- RESUME (next stable adb window): **GATED ON EXPLICIT USER GO per PHONE-WRITE RULE 11-07 (memory, binding): no Hermes flash/reboot/write without per-action consent in the moment - the standing approval is SUPERSEDED.** Mechanical sequence once user says go: adb reboot recovery -> mount /system (verify 277-class population) -> B1 push *.new -> B2 rm+dd img -> B3 rm+dd DB -> B4 busybox md5 BOTH (d35bef05/da34c637 hard gate) -> sync -> adb reboot -> verdict_poll onset-aware.
- CAVEAT: memory PHONE-WRITE RULE also flags 04d23523 magisk boot as BOOTLOOP-prone on factory-fresh /data (stock boot_verified.img 69490fbb = clean rollback); re-root state must be re-verified on-device before any flash day.
