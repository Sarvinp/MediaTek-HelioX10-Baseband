# Round 151 — The SIM IO queue is stuck; IMSI must come from the
# MD side — stock route resumed (modem-ver-151)

## Decisive observation (live logcat, no flash)
rild's radio buffer shows 5 `SIM_IO_EX` requests QUEUED in
RIL_CMD_PROXY_1 plus
  "Request timed callback to RIL_CMD_PROXY_1 is busy.
   total:6 requests pending"
— the framework's SIM record loads (incl. the IMSI read) are
**queued and never complete**. The MD is not answering SIM IO
AT commands (AT+CRSM family). Combined with
gsm.sim.ril.mcc.mnc=modem_error (AT+CIMI also fails), the
MD-side SIM transaction path is dead on r97.

## Consequence (closes the framework-side route)
No rild/framework patch can conjure the IMSI: the response must
come from the MD, and the MD's SIM-task response path was
stripped/broken in the custom build (the r114–r133 arc
documented this at the C level: SIM-task substrate removed).
The framework was never the blocker.

## Decision
Resume the STOCK route — it has the intact SIM subsystem. Plan:
1. Stock base = stock_verify.img + the proven line-85 nop
   (@0x1eba72) + the 0x2354c4 nop (both verified surgically).
2. Hunt the REAL mml1_rf_mipi.c:387 emitter at CALLER level:
   disassemble the assert print path — find the handler that
   prints "filename = %s"/"line = %d" (the '%s' format strings
   ARE in the binary: search stock for 'filename = ' / 'line = '
   and back-trace the dmesg print call), identify the assert-
   registry structure, and find which CHECK populates (mml1_
   rf_mipi.c, 387) — then NOP that one check's trigger.
3. If the 387 source still can't be located after the print-path
   back-trace: try stock on the PRISTINE EL08 (already in place)
   + a full MIPI-table rebuild from the tree's mml1_custom_mipi.c
   defaults (the check may compare against DRDI-custom tables
   that our NVD's EL09+ contain differently).

## State
- Phone: r97 READY, untouched. queue still stuck (reboots clean
  it; nothing destabilized).
- Patch bases: stock_assert85_nop.img + stacked
  stock_assert85_387_nop.img (017441bc) in modem-ver-142.
