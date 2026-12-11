# Round 143 — Pristine EL08 Didn't Clear mipi:387; Stock-Binary
# Metadata Analysis Next (modem-ver-143)

## NVDAM decoder success (big tool win)
- Decoded the 5MB pre-custom backup: 302 path records, per-record
  {u32 content_off, u32 size, path}; content blob at off+0x20000.
- Compared ALL 286 md/NVRAM records vs current /data files:
  **285/286 byte-identical** — only EL08_000 differs.
- Extracted pristine EL08 (16258B, 3858 bytes differ from current)
  → restored into /data/nvram/md/NVRAM/CALIBRAT/EL08_000
  (current kept at /data/local/tmp/EL08_000.cur.bak).

## Boot result
Stock + 2 nops + pristine EL08: STILL mml1_rf_mipi.c:387.
→ The MIPI check data is NOT from EL08 (or not only). The mipi
tables likely come from the MIPI table LIDs (EL09..EL1G MIPI-
related?) — but those are byte-identical to pre-custom... meaning
stock's check may be comparing RUNTIME state, or the table it
reads is from the /proc/dumchar 'nvram' raw partition (which we
NEVER touched — it predates and the 5MB img IS a copy of it, but
/proc layout differed so we never restored raw).

WAIT — critical realization: the 5MB backup = raw nvram
PARTITION dump (with runtime pointer structs = it was captured
from the partition, whose NVDAM includes cached struct data).
The partition itself was NEVER overwritten by anything we did
(all our NVD work = /data files). So the raw nvram partition
STILL HOLDS the stock-era data → stock MD should read it fine...
unless stock reads /data files (proven: EL08 mtime updates).

## Next moves
1. Disassemble stock's mml1_rf_mipi.c:387 check: find via the
   assert MESSAGE path — the handler prints 'filename'/'line'
   from the EE dump; instead find the CHECK by its call to the
   0x2354b4-adjacent table compare fn or by locating 'mml1_rf_
   mipi.c' as a compile-time __FILE__ in .text pools:
   mml1_rf_mipi.c was NOT found as a plain string (only inside
   the 5MB NVDAM!). In stock_verify.img search 'mml1_rf_mipi'
   directly — if found, its pool ref = the firing assert site.
2. Alternative: accept 2-nop stock + find what line 387 checks
   via the assert PRINT path handler (search stock for 'line =
   %d' format and work backwards).

## State
- Phone: r97 restored (booting). EL08 pristine version IN PLACE
  (harmless: r97 reads it too, values are stock-era).
- current EL08 backup at /data/local/tmp/EL08_000.cur.bak and
  PC D:/htc-modem/modem-ver-143/EL08_000.cur.
