# Round 70 — SMU Ungate Flashed; GET_IMSI Trigger Blocked by App-Enum Flakiness (modem-ver-70)

## What was built
- Deep RE of the MD IMSI path completed:
  - rmmi_crsm_hdlr ALSO ends in l4c_smu_exe_restricted_access_req — the
    SMU engine WORKS (that's why SIM_IO 6Fxx reads succeed)
  - l4c_smu_get_imsi_req decoded: gated by ctx[1317]!=1 => returns 0
    WITHOUT writing output (the original bug!)
  - l4csmu_get_imsi = memcpy(dst, *(0xf278085c)+0x1b6, 8) — SMU IMSI
    cache located
  - sim_select file table @0x732bee: index 23 = {0x6F07, type 2} —
    sim_read_imsi selects the right EF; fails at APDU/session level
- r70 = r69 + one 2-byte patch: nop 'bne' @0x3923f0 (ungate SMU read
  path). Packed sha 58277b3f, flashed.

## Test result (honest)
- r70 boots: READY, stable, no exceptions at T+10
- **GET_IMSI never fired this boot**: framework's USIM app enumeration
  hit a 'NO_SUCH_ELEMENT' storm (UiccCard msg 15) => app state never
  reached the records/IMSI stage. r69's first boot DID trigger GET_IMSI
  (GENERIC_FAILURE) — the app-enum is NONDETERMINISTIC across boots.
- Tried triggers: airplane toggle (cmd missing), phone-process restart
  (full USIM session alive but no IMSI ask), rild restart (state cached
  READY, skips read). Only a full boot sometimes fires it.
- muxd pts AT probe: pts/12 = echo loopback only; AP-side AT confirmed
  dead for the third and final time.

## Interpretation
The chain now needs the framework's USIM app enumeration to succeed
deterministically (the 'NO_SUCH_ELEMENT' responses during app probing).
That is the same EPIN/app-status half-working area from R65. The IMSI
machinery itself (thunk + ungate) is armed and waiting for a trigger.

## Next (ver-71)
1. Make app-enum deterministic: the NO_SUCH_ELEMENT comes from EF_DIR /
   app table reads — check WHICH EF returns 6a82/error during boot and
   patch that response (the same way CPIN was fixed in r61l)
2. Once app-enum completes, GET_IMSI fires -> thunk+ungate path serves
   the SMU cache (or zeros — then fill cache from working SIM_IO read)
3. Keep r70 as base (stable, all patches in)
