# Round 142 — 387-Nop Missed the Firing Site (modem-ver-142)

## What was done
- Found a line-387 assert THUNK at 0x2354b4 (push/mov/sub/cbnz/
  ldr fmt; movw r2,#387; ldr file-str; blx 0x3fb5e8) — surgically
  nopped its blx.
- Boot: STILL asserts mml1_rf_mipi.c:387 (same ~8s loop).

## Why
That thunk is one of MULTIPLE assert sites at line 387 — OR (more
likely) the actual firing assert passes line 387 differently
(literal pool u32, or a different immediate encoding my movw scan
missed, e.g. split across movt, or the file uses a SHARED assert
helper where 387 comes from a caller-passed register).

## Better method for next attempt (drop the imm-hunt)
The thunk I found (0x2354b4) had the __FILE__ path string pool —
but the file string for mml1_rf_mipi.c at 0x72f0c3 was NOT
referenced by any literal. So the FIRING assert uses yet another
path. The robust route: find ALL assert-handler entrypoints by
tracing what prints 'filename = %s'/'line = %d' (the dmesg format
strings) — find the COMMON handler in stock, then breakpoint-
style audit its callers via the EE dump... expensive.
PRAGMATIC ALTERNATIVE: r97's proven NVD currently FAILS stock's
checks. Two of the checks fired (EPHY:85, MIPI:387). This
strongly suggests the NVD the custom MD has been writing for 140
rounds is not byte-identical to stock-era data in the MIPI/RF cal
regions. The nvram_readonly_backup.img (pre-custom, 5MB NVDAM)
RESTORE remains the clean fix — but needs the raw→file NVDAM
decoder to extract LID ER1C/MIPI tables into /data/nvram format
(parsing NVDAM v5 header — feasible: header showed file-count
0x67bd8 bytes data).

## State
- Phone: r97 restored (booting).
- Two stacked nops preserved: stock_assert85_387_nop.img
  (sha e377a561).
