# Round 75 — lrsp Stub Redirect: FULL FIX CHAIN ASSEMBLED; r75 crash → r75b hardened (modem-ver-75)

## The complete fix chain (all pieces disasm-verified in the image)
1. Boot: sim_get_logicalNum_from_app → htc_imsi_try_fill (throttled)
2. l4c_smu_read_sim_req(0, 23=EF_IMSI, 0, 9, 3F007FFF, 0) issued
3. Response → l4c_smu_read_sim_lrsp (was an EMPTY 6-BYTE STUB — the
   root cause of fork (a): MTK shipped it unimplemented)
4. Stub redirected: b.w htc_read_sim_lrsp_impl (verified by objdump)
5. impl stores 9 IMSI bytes → CIMI thunk decodes → +CIMI: digits

## Test results
- r75: MD exception AT CIMI TIME (~939s) — our impl crashed it (raw
  write via cache_ptr() computed from *(0xf278085c)+0x1b6 = runtime
  garbage risk). PROOF the lrsp IS CALLED (redirect + routing work!).
- r75b (hardened: own static buffer, 32B scan, no pointer math):
  - boots stable, READY, NO crash on the CIMI path
  - the post-restart query cycle didn't fire this time (boot race) so
    the money shot (IMSI digits) not yet observed — need a cycle where
    'Exception querying IMSI' fires on r75b

## Next session (single decisive test)
Force CIMI (kill com.android.phone; repeat until the query exception
appears in logcat, then check gsm.sim.operator.imsi / CIMI response).
If digits appear → registration watch → rxlevel fix → BARS.
If still error with no crash → lrsp ran but found no imsi-like pattern
in msg (then dump msg bytes: extend impl to copy first 32B into a
static we can read back via a debug AT or ex-info assert).

## Artifacts
- D:/htc-modem/modem-ver-75/: r75 + r75b imgs, mk_r75.py, both .c versions
- Server: tree @ r75b source; /tmp/r75b.img
- Phone: r75b + rild v4 (current, stable)
