# Round 69 — CIMI Thunk Surgery LIVE; GET_IMSI wired; next assert layer reached (modem-ver-69)

## Careful-mode execution log
1. Golden state confirmed before touching (READY, 0 exceptions, rild 26min)
2. gdbserver attach + FULL memory dump of live rild (text+rodata+GOT) —
   static xref still dead end (string truly unreferenced; no ptr pool,
   no MOVW/MOVT). BUT memory dump = capability for future work.
3. PIVOT to MD-side (our home turf): rmmi_cimi_hdlr @0x3b2114 fully
   disassembled — calls l4c_smu_get_imsi_req (SMU path, dead on our
   build); response formatted '+CIMI: "%s"'.
4. sim_read_imsi @0x4e3010 analyzed: legacy PHB reader, works over the
   proven sim_al/sim_select engine, struct+5 = 9 raw IMSI bytes.
5. SOURCE SURGERY (no cave hack — 3 candidate caves all rejected as
   live data zones):
   - custom/modem/common/ps/custom_imsi_thunk.c added (compiled+linked
     after keep-alive anchored INSIDE custom_test_func)
   - htc_cimi_read_imsi_thunk @0x6a7182: calls sim_read_imsi, converts
     nibbles->ASCII digits at buf+1 (fmt reads +1), returns 0/-1
   - mk_r69.py retargets BL @0x3b2138 (disasm-verified this build) ->
     thunk; **verified by real disassembler**: bl 6a7182 <thunk>
   - every patch byte-asserted (mml1 via exact encodings f44f72c0/
     f2401283; wrevent 5 sites f3ca-verified)
6. r69 flashed (with prior "next until bars" mandate; careful sequence:
   verify → patch → verify → flash).

## Result @T+8..10min
- READY held; SIM_IO channel ALIVE (continuous 6Fxx SELECTs working)
- **GET_IMSI dispatched and reached the MD** (RILJ getIMSI → channel 3)
- Response: GENERIC_FAILURE => thunk RAN, sim_read_imsi returned error
  (legacy reader fails on USIM without session — needs EF-path work)
- T+10.8min: DSP assert RFD_MIPIevent@FMC returned (once) — r69 pushed
  the modem FURTHER into RF config than r68d ever reached (no IMSI
  attempts before). Not a regression of the nop set (byte-identical);
  it's the NEXT layer, now actually reachable.

## Artifacts
- D:/htc-modem/modem-ver-69/modem_1_lwg_n.img.r69-cimi-thunk.img (sha 0821ee60)
- mk_r69.py, custom_imsi_thunk.c, gdb dump files, live-rild memory dumps
- Phone currently: r69 + rild v4 (rebooted into NOT_READY after assert;
  expected to re-READY)

## Next (ver-70)
1. sim_read_imsi failure analysis: does it fail at SELECT (USIM ADF
   path) or READ? -> try '23' index meaning / alternate reader:
   sim_read_imsi_req_handler via message, or route through the WORKING
   channel: l4c path used by SIM_IO (reqeustUiccIO works!). Target:
   make the thunk read via l4c_sim_read_binary family (same engine the
   framework's 6Fxx reads use successfully RIGHT NOW).
2. The @FMC assert: same family as before — locate RFD table checks fed
   by ARM (the SEQ_C events reference DATA idx 0..12; CW DATA tables
   still skeleton = the DSP walk finds empty data deep in config).
   => port the CW DATA tables (stock corpus already extracted R67).
