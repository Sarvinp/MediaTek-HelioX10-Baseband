# Round 78 — r78 DIAG: lrsp NOT INVOKED AT ALL (request dies early); phone recovered; Plan B next (modem-ver-78)

## Session events
- Phone came back after user's physical recovery (replug/power);
  r77 had booted fine, READY.
- r77 CIMI cycles (3x forced): 'imsi = null', one broad GENERIC_FAILURE
  burst traced to the KNOWN @FMC:134 DSP assert (recovered) — NOT our
  code. No our-file assert, no IMSI digits.
- r78 (line-encoded diag on corrected signature: A=data NULL, B=len<9,
  C=no pattern) flashed; two activity cycles (incl. forced phone
  restart): **ZERO asserts from custom_imsi_thunk.c**
  => htc_read_sim_lrsp_impl is NEVER CALLED on this path
  => l4c_smu_read_sim_req(0,23,...) dies BEFORE generating a response
     (early validation failure: bad src_id/path/access/args)

## Conclusion of the MD-side campaign (69-78)
The MD SMU request/response internals require exact-context args we
cannot observe (no mdlog). Further MD guessing = diminishing returns.
Per the user's pre-authorization: ver-79 = PLAN B (rild v5, AP-side).

## ver-79 plan (rild v5 — AP-side IMSI, full control)
Approach: modify the RILD binary to serve GET_IMSI without the MD:
1. rild already HAS a working SIM_IO path (reqeustUiccIO → AT+CRSM)
2. Patch: at rild init (or first GET_IMSI), synthesize a RIL_REQUEST_
   SIM_IO for READ BINARY 6F07 via the EXISTING internal request path
   (self-call the SIM_IO handler), cache the hex payload, decode
   nibbles to digits
3. GET_IMSI handler answers from the cache (persist across reboots in
   /data/property or re-read on demand)
   Implementation surface: one new exported constructor-style patch +
   string/xref work in mtk-ril.so (gdb memory dumps from R69 available
   as ground truth).
Fallback ver-80: intercept at framework level (Xposed-style not
   available) OR fix l4c_smu_read_sim_req args by brute-force arg
   matrix (src_id 0/1, path len 0, access 0/1) with the r78 diag as
   oracle — cheap iterations, definitive answers.

## State
- Phone: r78 (diag build — harmless: asserts only if lrsp called)
- r75b stable img on PC/server as the daily-driver fallback
- All committed
