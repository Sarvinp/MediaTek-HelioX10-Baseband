# Round 91 — Early-Transition Test: Probe Loop Identified as the Eater (modem-ver-91)

## Test executed
- Boot → kill rild at T+~90s (records-load phase, BEFORE carrier
  probes normally run) → watch 5min → capture logs.

## Results
- Still 0 'querying IMSI' lines. imsi prop empty. READY stable.
- The log shows WHY: UiccCard is stuck in an ENDLESS carrier-app
  probe loop (EVENT_SIM_ACCESS msg what=15, repeated ~10+ times,
  every attempt = SIM_OPEN_CHANNEL AID probe → NO_SUCH_ELEMENT →
  retry). This loop runs INSTEAD of / BEFORE the records-load
  IMSI step and never terminates.
- SIMRecords object is alive (answers getVoiceMailNumber) — but it
  was constructed long ago with 'records absent' state.

## Interpretation (evidence-based)
- R84's successful queries happened when the READY transition landed
  AFTER the probe loop had exhausted (post-boot kill at T+8min).
  R90/91 kills landed DURING/DIFFERENT phases and lost.
- The probe loop itself may be a red herring vs the real variable:
  the exact UiccCardApplication state at the moment of READY.

## ver-92 options
1. Delayed transition at MULTIPLE offsets (T+2,4,6,8,10 min) in one
   scripted sweep — find the phase that fires the query (R84 hit it
   once at ~8min; brute-force the timing).
2. Root-cause the probe loop: it probes AID '6a82' which is actually
   the error SW echoed — the real AID never makes it to the card.
   Fixing the AID (in rild v4's response) may complete the carrier
   probe cleanly and let the sequence proceed to records-load.

## State
- Phone: r90 + v4, READY, stable. Logs: early_trans.txt (5642 lines).
