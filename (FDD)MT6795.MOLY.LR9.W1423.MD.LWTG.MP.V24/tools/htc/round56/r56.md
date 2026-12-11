# Round 56 — CHV Runs, Legacy Gate Ruled Out; Answer Stays DETECTED (modem-ver-56)

## Probes/tests
1. **UDF @ sim_al_verify_chv (0x4F4118)**: CRASHED (code2 0x4F412B) —
   the PIN/CHV phase EXECUTES. Every phase of SIM init now proven running:
   plug-in → ATR → EF reads → CHV → ready-tail ILMs → MM/NWSEL receive.
2. **Second FE01 gate found**: `sim_initialization` (legacy 2G-SIM path)
   has the identical check at 0x4e474e — unpatched by fix2.
   **r56b forced BOTH gates** → SIM state still NOT_READY, answer still
   `USIM/DETECTED/PIN_UNKNOWN`. Legacy gate ruled out.

## Where this leaves the SIM hunt
- EVERYTHING in the MD SIM state machine demonstrably runs
- The card-state answer the AP polls never upgrades
- Remaining candidates:
  a) The answer is filled by an l4c/ccci mailbox writer not yet identified
     (no obvious symbol; needs l4c disasm round)
  b) A "pin1=PINSTATE_UNKNOWN" sub-state computed from a chv_status field
     that never receives its confirmation value (async APDU cnf lost —
     same class as R23's original hypothesis, now localized to CHV cnf)
  c) The nuclear option: spoof the card-state answer (READY) — MM/NWSEL
     already believe SIM is ready, EF channel works, so attach may complete

## Recommendation for next session
Option (c) is now the highest expected-value move: two independent protocol
consumers (MM, NWSEL) already act on SIM-ready; only the RIL-facing answer
lags. Find its builder (l4c_sim_query_info_rrsp 0x3a85ec / RIL channel 3
handler) and patch the DETECTED byte to READY.

## Phone: r52b restored (stable baseline: clean boot, assert 8-21min,
   survives, search-cycling, RSSI 99 pending SIM).
