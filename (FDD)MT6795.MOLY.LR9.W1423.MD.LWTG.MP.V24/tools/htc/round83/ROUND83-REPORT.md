# Round 83 — siminfo Row Wipe: ALSO No Query; AP-Side Gates Exhausted (modem-ver-83)

## Executed
- Option A: siminfo row for our ICCID deleted from telephony.db
  (binary-safe pull → sqlite edit → push with correct owner/perms →
  journal removed → reboot). Provider rebuilt the row on boot (fresh
  subscription) — but 15-min watch: **0 IMSI queries, imsi empty**.
- Option B survey: MD has no clean AP-property setter (nmu_set_property
  = internal index store; rmmi_write_unsolicitedResultCode_plus exists
  but framework doesn't map arbitrary URCs to props).

## Conclusion after 3 rounds of trigger hunting
The framework on this HTC build simply does not issue the one-shot
IMSI query under our current conditions (v4 READY-lie + this card's
app table + current MD timing). Every AP-side gate has been exercised:
  phone-proc kill, rild kill, reboots, provider row wipe, airplane
  toggle — all 0 queries since ~r76.

## The strategic reassessment (for next session)
The v4 READY-lie may itself be the query suppressor: with CPIN=READY
faked from boot-t0, SIMRecords may take the 'locked/absent-records'
path instead of the fresh-load path that queries IMSI. TEST: revert
rild to ORIGINAL for one boot — SIM goes NOT_READY (true state), then
re-flash v4 AFTER boot (rild restart re-lying) → the NOT_READY→READY
transition happens LIVE with the framework watching = exactly the
transition class that fired queries in r69/70/75.
Sequence: swap orig rild → reboot → at T+4min swap v4 back → kill
rild (it restarts with v4) → watch 10 min for query.

## State
- Phone: r81 MD + v4 rild (sim NOT_READY at last check — the wipe
  reboot may still be settling; verify next session start)
- DB backup with row intact: D:/htc-modem/modem-ver-82/telephony.db
- All committed
