# Round 73 — Boot-Fill Hook Flashed; CIMI Fired and STILL Failed: Fill-Path Question Open (modem-ver-73)

## Built & flashed
- Hook: sim_get_logicalNum_from_app (always-compiled; first attempt in
  sim_get_card_status was DEAD CODE under __SIM_HOT_SWAP_SUPPORT__ which
  is now NONE — caught via missing symbol in ELF, relocated)
- htc_imsi_try_fill @0x6a71d0: throttled (every 32nd call, ≤50 tries)
  l4c_smu_read_sim_req(0, 23=EF_IMSI, 0, 9, path 3F007FFF, 0) while
  cache invalid
- Thunk v3 @0x6a721c: cache-valid check + decode
- Full verified patch set; BL retarget disasm-verified
- r73.img sha 0bc33212, stable on phone (READY, 0 exceptions)

## Test
- Boot + forced phone-process restart → this time the CIMI query DID
  fire ('Exception querying IMSI ... GENERIC_FAILURE')
- => The MD was asked, thunk executed, cache STILL read as empty/invalid
- Open fork (cannot distinguish without trace):
  (a) read_sim_req issued but its completion does NOT write the SMU
      cache at +0x1b6 (cnf handler routes elsewhere), or
  (b) hook never ran (sim_get_logicalNum_from_app not called in this
      modem's flow)

## Next session (ver-74) — decisive, in order
1. TRACE: add dhl_brief_trace(0xR74 marker,...) in try_fill + thunk;
   enable ccci mdlog read via /proc/ccci_log? (or rx via existing
   mdlogger setup) — confirm (a) vs (b)
2. If (a): find the read_sim cnf handler (l4c_smu_read_sim_req ->
   MSGID -> handler table; symbols: l4c_sim_read_imsi_cnf_hdlr exists)
   and either fix its routing or have it also memcpy into the cache
3. If (b): relocate hook to an actually-hot function (verify call
   density via trace first!)
4. Then CIMI serves real IMSI -> registration -> rxlevel fix -> bars

## Artifacts
- D:/htc-modem/modem-ver-73/ (img, mk_r73.py, custom_imsi_thunk.c, logs)
- Server: tree custom_sim_driver.c hook + custom_imsi_thunk.c r73
- Phone: r73 + rild v4 (stable, READY)
