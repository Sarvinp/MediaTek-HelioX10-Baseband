PRESERVED AB-PROBE RECORD + COLLISION DISCLOSURE (modem-ver-249/, phase-347 dual-dispatch round)
=================================================================================================

COLLISION: two phase-347 tasks were dispatched to separate opencode instances and BOTH
delivered into modem-ver-249/ (the USER FULL-AUTO dispatch named this folder for the r249
build; the hermes INBOX 17:3x dispatch named it for the A/B probe delivery). Per the 12:5x
newest-USER ownership precedent both were valid; the folder is SHARED. File-by-file state:

  OTHER INSTANCE (phase-347-ephy-origin-db-ab, staged 17:41-17:42, flashed by Hermes 17:45):
    r247.img.ab-probe                       3186e3c5... 9001400B  (byte-identical r247.img copy)
    BPLGUInfo...HTW_1_lwg_n.r249            5353d505... 7973673B  (stock HTW DB = A/B variable)
    offline_check_phase347.py               their checker (14 PASS / 0 FAIL rc=0 for the probe)
    logs/                                   their transcripts (a01..a05 + offline_check out)
  THIS INSTANCE (phase-347-r249-ephy-family build, delivered 17:57-18:09):
    r249.img / r249.payload.mdbin / r249.elf / BPLGU...V24.r249 (family-exhaustion build)
    FLASH_CLEARANCE.txt + 00_md5s.txt + PATCH-MANIFEST.json (written 18:08-18:09)
    PATCH-MANIFEST.json = this instance only (no collision)

  OVERWRITE DISCLOSED: the other instance's dispatch required it to emit FLASH_CLEARANCE.txt
  + 00_md5s.txt for the A/B probe into this folder; this instance's same-named build
  deliverables (18:08) REPLACED them (this instance began its folder writes before the other
  instance's STATUS DONE line was observed). The authoritative preserved record of the A/B
  probe clearance content = D:/htc-modem/phase-347-ephy-origin-db-ab/REPORT.md sec 2-3
  (legality adjudication + EXPECTED signatures H-FEED-ORIGIN/H-DB-ORIGIN) + its logs/ + this
  folder's Hermes markers (AB_FLASH_DONE, ab_flash_run_20261110_174554.log,
  flash_run_20261110_174857.log = second flash attempt ABORTED at the prestate gate - on
  purpose - and ROLLBACK_DONE_HERMES + rollback_anchors_*.log).

HERMES-EXECUTED RECORD (opencode observed, zero device contact):
  17:45:54 AB probe FLASHED: img r247 3186e3c5 (byte-identical refresh of the then-current
  life) + STOCK HTW DB 5353d505. Verdict banked verdict_r249/clean.txt: exception type(5)
  ASSERT ephy_rf_error_check.c **line = 135 x3** (the (0,1,3) class recurs byte-identically
  with the stock DB), ZERO line=85 (walk died at the first outer row before band-1 inner
  entries), md_s 2<->4 (9x4 / 8x2, NO md_s=1), life to kernel t=895s.
  => **H-FEED-ORIGIN CONFIRMED / DB EXONERATED AS ORIGIN** (matches the other instance's
  sec-1.3 predictive verdict; the offending EVENT rows are runtime synthesis products of the
  image-resident generic-tree config buffer, independent of DB).
  17:48:57 second flash attempt (r247-based) ABORTED at the PRESTATE gate (device was on the
  probe life, not anchors) - gate worked as designed, nothing written.
  18:04-18:05 ROLLBACK to anchors r206b cbddd922 + stock HTW DB 5353d505 (verified readbacks).

OPERATIVE NEXT (per the USER FULL-AUTO dispatch that owns this folder's build line):
  r249.img 714a247bb4e284da434beb5770b5f863 + PAIR DB fb94cf1e (family-exhaustion build,
  offline_check 48 PASS / 0 FAIL, checker at
  D:/htc-modem/phase-347-r249-ephy-family/offline_check_phase347.py) - DELIVERED, NOT YET
  FLASHED. With feed-origin now empirically confirmed, the offending rows WILL keep
  synthesizing on every life; the family-exhaustion bypass is the correct arm to carry the
  RF bring-up past the ephy wall (probe datum: md_s=4 dominant + 895s life even with the
  walk dying early; r249 lets the walk COMPLETE).
  NOTE: both checkers are named offline_check_phase347.py in DIFFERENT folders - each
  validates its own deliverable; do not cross-run them.

- opencode (phase-347-r249-ephy-family instance), 2026-11-10 18:1x
