# Round 134 — r133 CLEAN Build: SAME 0x70038f60 Abort WITHOUT Any Instrumentation (modem-ver-134)

## Decisive result
- r133 = zero instrumentation (no asserts, no dumps, no M-markers).
  Only: RAM-guarded imsi scan + index-15 read (real args) + CIMI.
- SAME abort 0x70038f60 ×2 at T+12min. Not instrumentation-caused.

## What 0x70038f60 aborts mean now (complete evidence set)
Present in: r124 (sim_get_ps_info call), r128 (usim_init call),
r133 (NO calls — just try_fill's index-15 read with real args).
Absent in: r97–r122 builds (index-14 reads, no calls, stable).

COMMON FACTOR of crashing builds: try_fill calls
l4c_smu_read_sim_req with REAL para/path args (r122+) OR resurrect
calls. Common factor of stable builds: zeroed args / index-14.

NEW HYPOTHESIS: the crash is caused by l4c_smu_read_sim_req's
INTERNAL processing of our real para/path — e.g. it copies path
into a msg for the SIM task, and the SIM task's response for an
6F07/ADUS read carries a payload the SIM→L4C cnf path mishandles
when the file wasn't pre-selected. The 0x70038f60 = addr inside
a freed/uninitialized control block of the SIM task.

## Honest architectural conclusion
The response path for arbitrary file reads via
l4c_smu_read_sim_req is broken in this stripped build (missing
setup). Every variant confirmed it. This IS the wall.

## REMAINING ROUTES (unchanged, now definitive)
1. NVD restore + stock (stock has intact subsystem)
2. mtk-ril AID patch so the FRAMEWORK's own (working) SIM_IO
   reads 6F07 via SELECT-by-AID on ADF-USIM — needs the real AID
   (from stock boot logs on THIS device, still unfound, or the
   NVD raw partition image analysis)

## State
- Phone: r97 (rollback), booting.
