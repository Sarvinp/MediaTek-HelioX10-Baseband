# Round 53 — SIM Stall Isolated to Downstream of the Ready ILMs (modem-ver-53)

## Evidence chain (this round)
1. RIL GET_SIM_STATUS: `{CARDSTATE_PRESENT, PINSTATE_UNKNOWN,
   APPTYPE_USIM, APPSTATE_DETECTED}` — app never advances DETECTED→READY;
   PIN state never even queried => MD-side state machine park
2. PHB_READY + SMS_READY unsols ARRIVE (radio log) => MD thinks init done
   at some level; AP reads ICCID 89981109000067608823 + EF_ECC fine
3. R23 archaeology confirmed: EF reads run, driver-level ready runs,
   `imc_mngr_sim_ready_req_handler` silent
4. Disassembly: the FE01 gate at `usim_initialization+0x10d8` guards the
   completion tail: 4× `sim_send_ilm` (dests 0x6d/0x7b/0x73/0x7f) + trace.
   `[r4+1400/1401]` magic = 1/0xFE written by `sim_plug_in_ind_handler`
   after `sim_al_reset`
5. **UDF probe @0x4F1A12 (first ILM site): CRASHED with LR=0x4F1A13** —
   the tail EXECUTES. fix2 works; the ready ILMs ARE sent.
6. => THE STALL IS DOWNSTREAM: peer modules receive the ILMs but the
   protocol/app-state chain to imc_mngr (and thence RIL app-state READY)
   never completes. Candidates: ILM dest-id mismatch (module renumbering
   between our libsim build and the rest?), msg-ID mismatch, or the
   receiver expects additional handshake (PIN verify phase).

## libsim is PREBUILT (mtk_rel/libsim.a) — no source. libcustom's
   custom_sim_driver.c = hotplug only (not app state).

## Also this round
- AT-port probing blocked (ttyC0/C2 owned by rild; no stty/timeout on
  this Android; ttyC1/C3 silent)
- Stock libsim binary is a different build (different codegen) —
  wholesale binary diff not viable

## Next (ver-54)
1. Identify ILM dest module IDs: 0x6d/0x7b/0x73/0x7f in OUR build's module
   table (MOD_* enum in source) — verify the receivers exist/expect msg
   0x505 (the ILM's msg id)
2. UDF-probe the RECEIVER side (e.g. MM's sim-ready handler) to find the
   furthest point the ready message reaches
3. Candidate fix: find the app-state writer ('DETECTED' is set where?) and
   what condition upgrades it — likely in smu/sim handler in libsim; binary
   patch that condition the way fix2 did

## Phone: restored to r52b (stable), rebooted.
