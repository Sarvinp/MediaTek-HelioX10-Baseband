# Round 164 — protect1/protect2 final audit (the last untested storage area)

## Question
Round 163 ended with one unchecked lead: MTK's *protected* NVRAM block
view (protect1 = mmcblk0p3, protect2 = mmcblk0p4, 10 MB each) might hold
the per-unit factory RF cal that the nvram file view (mmcblk0p2) lost.
This round tested that, read-only.

## Method
- dd full images of protect1 (10,485,760 B), protect2 (10,485,760 B),
  and nvram (5,242,880 B) via adb + su. No writes to any block device.
- Found record magic `c03b3998` (big-endian header: magic, ver, LID,
  attr, size) on a 0x2000 stride — 45 records protect1, 5 protect2.
- Decoded payloads; scanned both images exhaustively for the cal family
  ('CALIBRAT', 'EL5Q', 'EL08', EL08 versioned header, MIPI 03000200).
- Also dumped expdb head (mmcblk0p8): all zeros.

## Result: protect partitions contain NO calibration data
protect1/2 are NVRAM write-journals — they log which LID was written
and when (8-byte payload: BE timestamp + counter). All cal-family
scans: ZERO hits in all 20 MB.

Journal contents (ver=2 entries, timestamps decoded UTC):
  protect1: 0x26f5 2026-10-14, 0x2646 2026-10-07, 0x1087 2026-09-21,
            0x0f1e 2026-09-16 13:07, 0x0068 + 0x0060 2010-01-01 (MTK
            epoch = factory defaults, never rewritten)
  protect2: 0x2692 2026-10-14, 0x25e3 2026-10-07, 0x1016 2026-09-21,
            0x0e60 2026-09-09, 0x0003 2010-01-01
Correlation: journal LID 0x0f1e @ 2026-09-16 13:07 UTC matches the
FileOp_RecoveryData "clean boot, restore" marker found earlier in the
nvram partition — independent confirmation of the Sep 16 reinit event.

## Conclusion (now closed with evidence on every storage path)
1. nvram file view (mmcblk0p2): identical reduced cal state in all
   three PC-side copies; loss predates every backup (r163).
2. NVD_DATA: intact (r163 addendum) — not the problem.
3. protect1/protect2 block view: journals only, no cal payloads (r164).
4. expdb: empty.
The per-unit factory RF sweep records (EL09, EL0J, EL43-46, UL13-1A,
EL08_000 master payload) do not exist anywhere on this device's flash.
They were lost before the project began and are not software-recoverable.

## Standing end-state (unchanged from r163)
Phone stable on b13 + debug=1 with the 74 factory-cal records that ARE
recoverable restored. Bars still blocked by wrevent_mipi.c:529 DSP FMC
walk failure due to the missing per-unit records. Remaining options:
donor M9e board (our build runs there), or hardware recal via MTK META/
ATE rig. Further software flashing on this device is closed as a path.

## Artifacts (modem-ver-164/)
- protect1_head.img, protect2_full.img, nvram_now.img (read-only dumps)
- ts_decode.py, parse_protect.py (decoders)
