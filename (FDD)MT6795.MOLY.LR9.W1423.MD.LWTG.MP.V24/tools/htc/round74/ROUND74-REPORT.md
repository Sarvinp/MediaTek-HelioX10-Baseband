# Round 74 — TRACE + ASSERT DIAGNOSTICS: Hook PROVEN Live; Fork (a) Confirmed (modem-ver-74)

## Diagnostic series
1. r74 (dhl trace markers): built+flashed; markers not observable (no
   working mdlog capture — known limitation). Stable otherwise.
2. r74b (assert-once diagnostic in try_fill, latch-guarded):
   - build needed kal_public_api.h for the ASSERT macro (link error
     fixed)
   - flashed; MD asserted ONCE at ~520s post-boot with
     **filename = custom_imsi_thunk.c** in dmesg
   - => htc_imsi_try_fill EXECUTES and reaches the read-request call

## Conclusion: FORK (A)
The hook runs, l4c_smu_read_sim_req gets issued — but its completion
does NOT populate the SMU IMSI cache at *(0xf278085c)+0x1b6. The read
result routes elsewhere (internal SMU/phb buffers).

## ver-75 plan (final IMSI approach options, ranked)
1. **Intercept the completion**: find l4c_smu_read_sim_req's MSGID and
   its cnf handler (l4c_sim_read_imsi_cnf_hdlr @0x394f44 handles a
   related flow); hook OUR code at the handler entry: copy the 9-byte
   payload into the cache, then call the original. One binary patch +
   source function; disasm-guided.
2. **Direct sync read in thunk**: call sim_al_read_binary directly with
   manually-crafted SELECT on an open session (needs session handle RE).
3. **rild v5**: answer GET_IMSI from the data the framework ALREADY
   reads — the ICCID/SIM_IO channel proves the transport; if the MD
   can't be made to serve IMSI cheaply, do the EF 6F07 read from the AP
   side via rild's own CRSM machinery and cache the answer in the .so.

## State
- Phone: r74b (assert build!) — one MD reset at boot expected each
  boot; NOT a daily-driver build. Next flash should be r74 (clean) or
  ver-75 directly.
- Server tree has r74b source; PC has both imgs.
- Committed separately.

## Key addresses (verified this round)
- htc_imsi_try_fill @0x6a71d0 (r74b), thunk @0x6a722d
- dhl_brief_trace @0x117e1c; l4c_smu_read_sim_req @0x392838
- l4c_sim_read_imsi_cnf_hdlr @0x394f44 (completion-path lead)
