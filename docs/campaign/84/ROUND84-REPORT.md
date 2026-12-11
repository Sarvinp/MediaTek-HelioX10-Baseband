# Round 84 — SUPPRESSOR HYPOTHESIS CONFIRMED: Live Transition Fires the Query (modem-ver-84)

## Direct answers to the user's questions
- R83 did OPTION A fully (siminfo row wipe — executed, failed cleanly)
  and only SURVEYED option B (no clean MD→AP prop channel exists:
  nmu_set_property = internal; URCs don't map to props).

## ver-84 executed the transition hypothesis — CONFIRMED
1. Booted with ORIGINAL rild: true NOT_READY observed at T+8min
2. Swapped v4 .so in live + killed rild (restarts lying READY)
   => framework witnessed a LIVE NOT_READY→READY transition
3. RESULT: **5 IMSI query events fired** ('Exception querying IMSI'
   back in the logs for the first time since r75!)
   => The v4-from-boot-t0 READY-lie WAS the suppressor. Proven.

## Remaining failure: MD answers GENERIC_FAILURE
The query now flows but r81's EMM source (instance+14) didn't yield a
valid pattern — either EMM's context is still empty (EMM itself never
completed a USIM attach, so its imsi buffer is zeroed) or populated
later than the query. Second forced transition (warm EMM, 20min
uptime): query fired once, still error.

## Interpretation (final honest state)
- The QUERY side is now SOLVED and repeatable (live-transition recipe)
- The DATA side has one remaining unknown: does CEmmUSIMSrv+14 EVER
  hold valid IMSI on this build? EMM engages (polls) but without a
  real attach it may never fill its imsi member. That would close the
  EMM source too — leaving the ORIGINAL approach as the only true
  data source: the card read itself (SIM_IO 6F07) issued by rild v5.

## Next session (ver-85) — the definitive data path
rild v5: since the framework NOW queries on live transitions, patch
rild's CIMI handler path instead: rild sends AT+CIMI via runtime-built
string; find the builder via gdbserver breakpoint on at_send_command
(the R66 tooling WORKS for attach+dump; breakpoints failed but we can
BREAK by patching an int3-style bkpt via the memory dump diff... or
simpler: patch the +CIMI response PARSER in rild to accept a +CRSM
hex response and DECODE it — then change our MD CIMI handler to emit
'+CRSM: 0,0,<hex-of-9B>' instead of digits! Both sides ours, both
simple string-level patches, verified against dumps we hold.

## Recipe bank (for future sessions)
- Force IMSI query: boot orig-rild OR kill rild when v4 installed
  (live NOT_READY→READY transition); query fires within ~4min
- Binary-safe db pull: su cp to /sdcard (direct cat corrupts)
- Phone currently: v4 rild + r81 MD (stable, READY)
