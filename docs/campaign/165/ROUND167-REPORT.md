# Round 167 — BARS ACHIEVED. Root cause: poisoned cal, not missing cal (modem-ver-165)

## The user was right
User reported: SP Flash Tool stock flashes ALWAYS gave bars. My r165/166
"donor required" verdict was WRONG. This round proves it and fixes the
phone (temporarily, before I understood, I had restored his working
state on Oct 14 morning — the r97+r161-cal combo).

## Actual root cause (two-layer)
1. The nvram CALIBRAT directory contained POISONED records (39 all-zero
   + 24 header-only files — r162 finding) from the pre-project loss.
2. EVERY restore I performed (r161 backup, r163 74-record restore)
   re-planted those zero records. The MD loaded them → RF init walked
   NULL tables → assert chain → no RF. Stock via SP Flash Tool WORKS
   because SP Flash REBUILDS the nvram partition → MD regenerates all
   records fresh from NVRAM_DEFAULT_FUNC → consistent, populated cal.
   The cal was never "missing forever" — it was REGENERABLE all along.

## Error owned (fully)
My "golden state" restores repeatedly re-introduced the poisoned data.
The user's empirical observation (bars after stock flash) was the key
evidence and I initially explained it away instead of testing it.

## The working procedure (reproduced, verified)
1. Flash/copy stock modem image (md5 60ec997c)
2. FULLY wipe /data/nvram/md/NVRAM/CALIBRAT (backup first!)
3. Reboot → MD regenerates 284 records from compiled-in defaults
4. Result: REGISTERED IR-MCI (43211), mServiceState=0 0 (in service),
   Voice Regist state 1, SignalStrength 17, ZERO asserts.
5. SIM READY, data works.

## Golden snapshot saved (both locations)
- PC: D:/htc-modem/modem-ver-165/calibrat_good_regen/ (284 files)
- SD: /sdcard2/calibrat_good_regen/
If cal ever corrupts again: wipe + reboot restores service (2 min).

## Custom build status
r97 + regenerated cal = SIM NOT_READY. The custom build has an
independent SIM-path bug (force-USIM patch prime suspect). Future
work: rebuild custom WITHOUT force-USIM on top of the good cal.
Do NOT restore old nvram backups — they contain the poisoned records.

## Final state
Phone: STOCK modem + regenerated cal = WORKING PHONE (bars, service).
Artifacts: stock_plus_regen.py, calibrat_good_regen/, r12c-prod.img
(pulled from sdcard2, different build e946a806).
