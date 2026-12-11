# Round 163 — Factory cal backup FOUND + restored; 529 persists
# (modem-ver-163)

## The user's backup contained the missing data!
phone-backup/firmware/modem_1_lwg_n.img (9248164B,
md5 60ec997c) = FULL stock image 0x8d1da4 with the NVRAM
file-table embedded (@0x8b6800-0x8b8000) AND all record
blobs (0x88xxxx-0x8acxxx).

## Extraction + restore
- Cracked the table format: entry = name(5)+ver(4)+zeros(5)
  +u32 index +u32 size +u32 offset +u32 0x1400+u16, 0x35B/entry.
- Verified: phone's own populated files (EL5U_001, EL3A_000)
  matched backup blobs VERBATIM → backup is genuine.
- 74 records where the BACKUP copy is more populated than the
  phone's (many were 3-12% vs 20-45%) extracted and pushed to
  /data/nvram/md/NVRAM/CALIBRAT/ (ownership radio:system, 660).
  All 74 installed OK. Everything reversible (originals in
  modem-ver-161/nvram_calibrat/).

## Result: 529 STILL FIRES
T+5 with restored cal: wrevent_mipi.c:529 loop unchanged,
SIM NOT_READY, RSSI 99. Also EL08_000 (16KB record) has no
verbatim match in the backup — the backup image predates or
postdates some cal writes; it's not a perfect snapshot.

## Interpretation
The backup is a MODEM-firmware backup (radio images + mddb),
not an NVRAM partition dump. Its embedded record copies are
the installer's payload — same data the phone already had.
The truly device-specific cal (RF sweeps done at HTC factory
with the test equipment) lives in the nvram PARTITION
(mmcblk0p2) which we already scanned: only ~6.5KB survives.

## Remaining possibilities
1. The restored 74 records have correct HEADERS but the DSP
   may need the /data re-index (reboot done) — asserted 529
   unchanged, so no.
2. TWRP backup from BEFORE the bad flash (if it exists on
   the SD card / user's PC) — that would have the real
   mmcblk0p2 state. ASK USER for any TWRP backup folder.
3. SP Flash Tool readback of mmcblk0p2 from ANOTHER working
   M9e (donor) — needs donor device.
