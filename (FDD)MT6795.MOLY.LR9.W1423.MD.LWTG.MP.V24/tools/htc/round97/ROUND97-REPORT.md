# Round 97 — Direct 0x4BF Sender Flashed: Query Fires, Answer Still Empty (modem-ver-97)

## Flash + tests
- r97 (crafted 0x4BF msg: 6F07/idx0/size9/path 3F007F20, single-shot
  ~T+6min) flashed. Boot clean, READY, 0 exceptions — the crafted
  message did NOT crash the SIM task.
- Exact R92 recipe (reboot → kill at T+8min): query fired (full RILJ
  chain visible: getIMSI → RIL_CMD_PROXY_1 channel 3 → response).
- Answer: GENERIC_FAILURE again — my_imsi still empty.

## Reading of the evidence
- The crafted message either (a) was ignored (msg rejected silently),
  (b) its response routed to the PHB task cnf handler (which our
  smu-side capture does NOT see), or (c) the 2G path 3F007F20 failed
  on this USIM (needs ADF-USIM path via AID).
- Most likely (b): the 0x4BF response goes to phb_IO_sim_read_cnf
  (the PHB task's handler) because the sender identity in the ilm
  (phb_send_ilm's src) routes it there. Our capture hook sits on
  smu_sim_read_cnf_handler — wrong room.

## ver-98 plan (one move)
Hook phb_IO_sim_read_cnf entry (@0x40f094, 1520B, LOCAL) with the
same observe-only entry-veneer used for the smu handler — then
WHATEVER the 0x4BF response contains lands in our capture scan.
Also try USIM path variant (AID) as fallback in the same build.

## State
- Phone: r97 + v4, READY, stable. mServiceState now shows 1 1 (was
  1 3) — voice reg state moving, unrelated but noted.
