# Round 154 — Binder door found; wrong door identified; one step
# left (modem-ver-154)

## Confirmed live (logcat with fresh eyes)
A `service call phone 76` with the decoded args produced:
```
RILJ > iccIO: SIM_IO 0x6f07 0xb0 path: 3F007F20
RILC-MTK: dispatched to RIL_CMD_PROXY_1 → channel 3
RILJ < SIM_IO error: GENERIC_FAILURE
```
**The binder call WORKS end-to-end** — a real SIM_IO for
EF_IMSI (6F07, READ BINARY, path 3F007F20) reaches the MD. The
MD answers **GENERIC_FAILURE** for 6F07 specifically, while the
phone app's own reads of 6fb7/6fad/6f38 (also 7F20) succeed with
sw 91 34. Reply envelope constant 0x6f for all EFs via txn 76 =
its reply marshalling is broken/different, but the DISPATCH is
real — the MD-side failure is the true blocker for 6F07.

## What this means
- The MD accepts SIM IO but **rejects EF_IMSI reads** (6F07)
  with GENERIC_FAILURE while serving other 7F20 EFs.
- MTK MDs normally restrict EF_IMSI to the internal GET_IMSI
  path — and our custom MD's GET_IMSI (AT+CIMI) is dead
  (modem_error). Two broken halves of one door.

## Remaining options (both MD-side, one flash each)
A. **mtk-ril GET_IMSI patch**: MTK's GET_IMSI handler sends
   AT+CIMI which fails. REPLACE its data source: respond with a
   SIM_IO read of 6F07 (the working path!) — i.e. patch mtk-ril
   so GET_IMSI issues AT+CRSM=176,28423,0,0,15,"3F007F20"
   instead of AT+CIMI. AT+CRSM = the SAME channel the working
   SIM_IO uses. This is a small, testable rild-only patch
   (kill rild to apply; no modem reboot).
B. **Stock route** (paused): intact subsystem answers CIMI.

## Recommendation
Option A next session: locate mtk-ril's GET_IMSI dispatch (the
request-115-style descriptor table is string-driven; find the
"CIMI" request string in the runtime descriptor table via the
65MB rw dump we already hold — search it for 'CIMI'), patch the
command string to the CRSM equivalent, restart rild, watch
SimRecords load the IMSI.

## State
- Phone: r97 READY. Everything from this session offline/PC-side
  except harmless binder probes.
