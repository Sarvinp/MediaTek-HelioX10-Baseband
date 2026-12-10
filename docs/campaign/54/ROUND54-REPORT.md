# Round 54 — SIM-Ready Web Mapped; Timing-Race Hypothesis (modem-ver-54)

## Findings
1. Ready-handler web exists in firmware (all in the ELF):
   - nwsel_ctrl_sim_ready_ind_handler (NAS PLMN selection)
   - mm_ctrl_sim_ready_ind_handler (MM)
   - CEmmReg/CEmmSec ftbl_sim_ready_ind (EPS)
   - imc_mngr_sim_ready_req_handler (IMS — silent per R23)
   - USIME state machine has explicit `USIME_WAIT_FOR_USIM_READY_IND` state
2. MSG_ID_SIM_READY_IND = **0x484** (compiled from headers on server)
3. The ILM tail's r1=0x505 is NOT the msg id (msg id rides in the local-para
   struct; local-para type 0xF6D=3949 not in public headers — prebuilt enum)
4. libsim's dest module IDs (0x6d/0x7b/0x73/0x7f) and receivers come from the
   same prebuilt world — internal consistency is plausible; PHB/SMS ready
   unsols (different senders) DO arrive

## Hypothesis (leading, untested)
**Early-ILM race**: fix2 force-passes the FE01 gate, so usim_initialization's
completion tail may fire BEFORE the peer tasks (MM/EMM/nwsel) are ready to
receive; ILMs to not-yet-created queues get dropped; no re-send exists =>
app state never upgrades from DETECTED. Stock's natural timing (gate passes
on true session state, later) avoids the race.
Consistent with: tail executes (R53 probe), receivers silent, EF reads fine.

## Candidate tests (next round)
A. Delay, don't force: patch the gate to WAIT (loop on the real [r4+1400]
   value) instead of forcing equality — risky (could hang SIM task)
B. UDF-probe mm_ctrl_sim_ready_ind_handler + nwsel handler on r52b+fix2:
   if silent => race/drop confirmed; then implement re-send or delayed force
C. Compare OUR natural gate behavior: flash build WITHOUT fix2 and UDF the
   plug_in path to learn what [r4+1400] actually becomes (0xFE01 or not) on
   this device/SIM
D. The nuclear simple option: patch the GET_SIM_STATUS answer path to report
   READY (state spoof) — SIM files ARE readable, PIN unknown though; MM
   attach would then attempt IMSI read via the working EF channel and could
   complete registration even with a spoofed state.

## Phone: r52b, stable (assert ~21min, survives, search-cycling, RSSI 99)
