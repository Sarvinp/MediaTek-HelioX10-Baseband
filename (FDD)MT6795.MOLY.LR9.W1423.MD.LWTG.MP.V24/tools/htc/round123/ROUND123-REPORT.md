# Round 123 — r122 (Real Args): Same Abort; the Handler Path Is Fundamentally Hostile (modem-ver-123)

## What happened
- r122 (real para/path/len args, index 15) flashed. Data abort
  @0x4000109 at T+12.3min — IDENTICAL to r105/117/121.
- Rolled back to r97; phone recovering.

## Full honest assessment after 8 request-mechanism attempts
The abort at 0x4000109 occurs whenever ANY 0x4BF response arrives
at the L4C cnf handler from our read request — real args, zeroed
args, any index, guards or not. The variable that never changed:
THE RESPONSE IS ROUTED TO A HANDLER whose expectations our request
cannot satisfy, because the request itself lacks a prerequisite we
haven't identified (some session/file-context established
elsewhere in the SIM task before file-info even runs).

## Strategic conclusion
20+ rounds of mechanism attempts (r103–r122) on MD-internal read
routes have all hit the same wall from different angles. Each
attempt is quickly diagnosable now (great instrumentation work
this session), but the wall itself is the in-tree architecture:
the read path requires a request-context chain we cannot forge
without the file-info exchange that USIM cards reject.

## The two honest options remaining
1. NVD restore + stock-image readout (risky but proven-data route;
   we have NVD_DATA.stock.tar + would full-backup first)
2. Keep RE'ing the SIM task's file-info flow (the prerequisite
   chain) — deeper, slower, but zero-risk

## State
- Phone: rolled back to r97 (booting), expected READY.
- All r122 sources committed for forensics.
