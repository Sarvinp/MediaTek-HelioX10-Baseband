# Round 82 — Provider DB Accessed; Reboot-Long-Watch Also 0 Queries (modem-ver-82)

## Progress
- telephony.db pulled binary-safe (su cp to /sdcard; direct cat/pull
  corrupts via tty CRLF). siminfo table: one row for our ICCID
  (89981109000067608823, mcc=0/mnc=0 — never populated).
- Key correction to my R81b theory: phone-proc kill does NOT restart
  rild, so SIM-state transition (the real query trigger) never
  re-occurred in those 8 cycles. Fresh full reboots are the trigger.
- Executed: full reboot + 20-minute uninterrupted watch: STILL 0
  queries. The query suppression is real and persists across reboots.

## Interpretation (current best)
On r69/70/75 boots the query fired; since ~r76 boots it stopped. The
difference is NOT the framework DB (row unchanged) — it's the BOOT
RACE outcome: the query fires only when the app-enum completes in a
specific order (SIM app READY during records construction early).
Recent builds may have shifted MD timing (r77-81 code changed layout).
The race window narrowed to zero.

## Next session (ver-83) — two options
A. Delete the siminfo row + reboot (still worth one test — forces the
   framework through fresh subscription creation).
B. (STRONGER) Remove the dependency on the framework query entirely:
   make the MD PUSH the IMSI. We control rmmi: add a boot-time task
   in the thunk's try_fill: once EMM IMSI (instance+14) becomes valid,
   CALL rmmi's URC generator to emit an unsolicited +CIMI-like URC /
   or write gsm.sim.operator.imsi via the ccci property channel the
   MD already uses (mtd props). The 'init.svc.radio.*' prop path from
   MD exists (rild tellshtc prop seen in logs!) — the MD can set
   system properties via ccci. Find the MD->AP prop setter symbol.

## State
- Phone: r81 + rild v4, READY, stable
- telephony.db copy on PC for option A
