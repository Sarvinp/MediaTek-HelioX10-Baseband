# Round 92 — Timing Sweep: T+8min Fires the Query; MD Answered FAILURE (machinery confirmed live) (modem-ver-92)

## Sweep results (single boot, kills at T+2/4/6/8/10)
| offset | queries | imsi |
|--------|---------|------|
| T+2    | 0       | -    |
| T+4    | 0       | -    |
| T+6    | 0       | -    |
| T+8    | **1**   | -    |
| T+10   | 0       | -    |

- T+8min kill = the phase that fires 'querying IMSI' (matches R84).
- Response: 'Exception querying IMSI ... GENERIC_FAILURE' = the MD
  was asked, our CIMI handler ran, and all three tiers were empty:
  my_imsi capture NEVER matched, EMM empty, SMU empty.

## What this proves
- The full query path is REPRODUCIBLE now: reboot → kill rild at
  T+8min → framework asks GET_IMSI → r90 CIMI executes.
- The ONLY missing piece = 9 bytes in my_imsi. The re-armed
  try_fill request + cnf entry-hook capture did NOT catch data:
  either the 0x4BF response never reached smu_sim_read_cnf_handler
  (routing), or the data sits deeper in the message than 96B.

## ver-93 plan
1. Instrument the RESPONSE path: one-shot assert (r74 trick) inside
   htc_read_sim_lrsp_impl (R75 hook — is the lrsp ever invoked?)
   and/or extend capture scan depth (96 → 256B) + log offset when a
   parity byte is seen.
2. If lrsp never fires: the 0x4BF response routes elsewhere; find
   the actual receiver (SIM task sends response msg — hunt its
   msgid, likely 0x4C0, and hook THAT entry).

## State
- Phone: r90 + v4, READY, stable through the whole sweep (5 kills!).
