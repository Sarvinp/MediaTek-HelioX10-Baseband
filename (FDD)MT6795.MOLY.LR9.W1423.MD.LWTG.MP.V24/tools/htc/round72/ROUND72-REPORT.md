# Round 72 — Cache-Fill Thunk v2 Flashed; Trigger Remains the Gap (modem-ver-72)

## Incident log (honest)
- Phone went `offline` spontaneously at r72 push time (r72 NOT written;
  verified on-phone image byte-identical to r71 after recovery; 0
  exceptions, 83min uptime). USB/reboot hiccup, not a bad flash.
- After user replug: r72 flashed cleanly (push+install verified).

## r72 contents
- Thunk v2 @0x6a7184 (188B, source): on CIMI → check SMU cache → if
  valid decode digits to ASCII and answer; if empty → issue ONE
  l4c_smu_read_sim_req(src, file_idx=23 EF_IMSI, para 0, len 9,
  path 3F007FFF, access 0) [async, engine proven by CRSM] → return
  error (framework expected to retry)
- Full patch set re-applied with byte-asserts; BL retarget
  disasm-verified (`bl 6a7184 <htc_cimi_read_imsi_thunk>`)

## Test results (2 boots + phone-process restart)
- STABILITY: READY throughout, 0 exceptions, 17+ min
- IMSI query never fired this cycle: the framework's SIMRecords loads
  with 'empty imsi' WITHOUT re-querying (one-shot query behavior on
  this Android; the retry loop I assumed doesn't exist post-load)
- => r72's fill+serve logic is armed but the CIMI trigger is
  NONDETERMINISTIC (boot race decides whether the query happens at all)

## The precise remaining gap
1. TRIGGER: issue the cache-fill at MD boot time (source hook in
   custom_sim_driver.c — sim_init_all_cb is OUR source file; needs a
   card-up delay mechanism, e.g. ride an existing sim-ready callback
   like rac_l4c_sim_ready_ind_msg_handler @0x39c499, or a kal timer)
2. Then CIMI (whenever it fires) reads a filled cache → real IMSI
3. Then: registration → rxlevel RSSI fix → bars

## Recommendation for next round (ver-73)
- Add boot fill: call htc_imsi_boot_fill() from a card-ready point.
  Cleanest candidates found: rac_l4c_reg_req_msg_handler (runs on SIM
  up), or kal_timer from sim_init_all_cb. Rebuild, flash, then 3-boot
  statistical test of CIMI outcomes.
- Also fix the query trigger on AP side optionally: rild v5 could
  answer GET_IMSI from a cached read (rild-side storage), removing
  dependence on framework behavior entirely.

## Artifacts
- D:/htc-modem/modem-ver-72/modem_1_lwg_n.img.r72-cache-fill.img (sha 526463ed)
- custom_imsi_thunk.c v2 on server + PC; mk_r72.py; logs/
- Phone: r72 + rild v4 (stable)
