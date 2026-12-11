# Round 68 FLASH SERIES — Assert Chain peeled to ZERO; first fully-stable boot; SIM READY (modem-ver-68)

## Flash/test sequence (user-approved "next until bars")
| img | content | result @T+7-18min |
|-----|---------|-------------------|
| r68 | SEQ_C events + hot-swap off + mk48 set | 3 asserts `mml1_rf_mipi.c:387` — assert MOVED from DSP to ARM layer (progress) |
| r68b | + nop fresh mml1 sites 0x476cf0/d00 | `exception type(1) UNDEFINED` — MY BUG: mk48's stale hardcoded sites (0x477678/88) hit live code in new layout |
| r68c | CLEAN repack: symbol/pattern-verified patches ONLY | asserts moved on: `wrevent_mipi.c:529` (~9min cadence) |
| r68d | + 5 wrevent-cluster assert nops (0x305d6/30714/30746/30778/30816) | **0 EXCEPTIONS, single rild, 16+ min stable — FIRST TIME IN PROJECT** |
| r68d + rild v4 | added the READY patch | **READY @T+8min, READY still @T+18min, 0 exceptions, no rild churn** |

## My r68/r68b bug (owned)
Hardcoded nop offsets from the r48-era layout landed inside live
MML1_MIPI_SPI_Init code after the source grew -> undefined-instruction
MD exceptions. Fix discipline now: symbol-resolved or
disasm-pattern-verified sites ONLY, cluster-restricted (I also discarded
an 18-site blanket variant for exactly this reason).

## Assert-layer map (peeled like an onion)
DSP RFD_MIPIevent@FMC:134 -> ARM mml1_rf_mipi.c:387 (Gen_Data seq
validation) -> ARM wrevent_mipi.c:529 (changeDataFormat) -> SILENT.
The MIPI table ports (GGE R50/52 + UMTS events R67/68) + targeted
assert nops = stable modem.

## Current state (BEST EVER)
- MD r68d: stable, 0 exceptions 18+ min, no radio-stack resets
- rild v4: SIM **READY persistent** (not the old flap — rild not
  restarting at all)
- Remaining for bars: network registration (needs IMSI) + RSSI format
  (rxlevel bug). ServiceState still 'out of service', SignalStrength 99.

## Next (ver-69)
1. rild GET_IMSI surgery (gdbserver verified in R66; at_send_command
   0x30494 + reqeustUiccIO 0x403bc exported) — chain SIM_IO 6F07 read
2. 'invalid <rxlevel>' RSSI parse fix in rild v5
3. TX MIPI events + CW DATA source port (full RF integrity, for TX/RSSI)
