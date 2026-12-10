# Round 55 — ILM Delivery Chain PROVEN INTACT; Park Narrowed to Card-State/PIN (modem-ver-55)

## Probes (UDF, R23 method)
- R53: usim_initialization ready-tail EXECUTES (LR 0x4F1A13)
- R55: mm_ctrl_sim_ready_ind_handler CALLED — crash LR 0x456A0A lands in
  libmm's message dispatcher (mm_ps_other.obj) => **MM receives the ready ILM**
- R55b: nwsel_ctrl_sim_ready_ind_handler CALLED — crash LR 0x488B7C inside
  libnwsel nwsel_main.obj dispatcher => **NWSEL (NAS selection) receives it too**

## Conclusions
1. Early-ILM-race hypothesis (R54) is DEAD — delivery works to multiple peers
2. The protocol stack KNOWS the SIM is ready (MM + NWSEL notified)
3. The remaining park: the CARD-level state the AP polls (GET_SIM_STATUS =>
   USIM/DETECTED/PIN_UNKNOWN). sim_query_info_req_handler (0x4e2288) builds
   that answer from sim-task state; PINSTATE_UNKNOWN = the PIN status phase
   (CHV) never completes/returns. Machinery exists (sim_al_verify_chv,
   chv_status @0xf32b7e48) but the state never lands.
4. Working theory now: the PIN/CHV status APDU phase stalls (like the EF
   reads once did) — OR the DETECTED answer is computed from a struct flag
   that the forced-gate path skips setting (the forced path diverges from
   the natural flow between gate and the flag store).

## Ver-56 candidates (in order of cost)
1. UDF-probe sim_al_verify_chv + the chv_status writers — does the PIN phase
   even start?
2. Disasm the GET_SIM_STATUS answer construction end-to-end; find the exact
   byte that stays 'DETECTED'; trace its writers (like the 0xFE01 hunt) and
   binary-patch the final store — the fix2-style approach at the right spot
3. D (nuclear, from R54): spoof card-state answer to READY and let MM attach
   over the working EF channel

## Phone: restored to r52b (stable), rebooted.
