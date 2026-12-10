# Round 95 — r95 Sweep Build Flashed: Query Fired; Sweep Needs Longer Runtime (modem-ver-95)

## Flash + boot
- r95 (file_idx sweep 0..39 + msg+8 observatory) flashed cleanly.
- Boot: 1 assert at T+13.5min — RFD_MIPIevent.c@FMC:134 = the KNOWN
  r66/r69-era sporadic class (NOT our sweep; paras all 0). MD
  self-recovered to READY within ~4 min. No new crash classes.

## Transition tests
1. T+8min: 1 'querying IMSI' fired → GENERIC_FAILURE (sweep hadn't
   reached the IMSI index yet: probes are throttled ~1/36s, 40
   indices ≈ 24min of uptime needed).
2. Post-recovery transition: 0 queries (phase missed — expected;
   recipe requires the T+8min-of-boot window).

## Status
- The self-terminating design is intact: once the sweep hits the
  true IMSI index, my_imsi_valid stops further probes and CIMI
  answers the next query.
- Next: let the phone run 30+ min so the sweep completes, then fire
  the query (kill rild) and check for the first REAL IMSI answer.
- The msg+8 observatory data will be readable from a md memory dump
  if needed (obs_idx[10] array in custom data).

## State
- Phone: r95 + v4, READY, stable (1 known-class assert, recovered).
