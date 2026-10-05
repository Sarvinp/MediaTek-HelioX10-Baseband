# Round 112 — Observability Answer: Capture NEVER RAN; Fault Is the Handler Itself (modem-ver-112)

## Result (decisive)
- r112 flashed; data abort @0x3d096d (smu handler +0x18) — SAME as
  r104/105. Critically: NO "filename = custom_imsi_thunk.c" marker
  in dmesg → **M1 never fired → htc_sim_read_cnf_capture NEVER
  executed.**
- The handler faults at its OWN +0x18 BEFORE reaching any point
  where our capture could run (our entry hook runs the capture
  FIRST — if the hook had been entered, M1 would have fired and
  reset the MD before the handler body could abort).

## Logical conclusion (closes a 5-round arc)
- The 0x4BF response (raw or indexed) NEVER reaches
  smu_sim_read_cnf_handler. The r104/105 aborts were the handler
  processing SOME OTHER message (its own valid traffic) — not ours.
- Our index-14 request's response is consumed elsewhere (likely
  l4c_smu_read_sim_lrsp — which our r90 stub-redirect ALREADY
  captures and my_imsi-scans... and it stays empty => the read
  either fails at the SIM task or the response has no IMSI-shaped
  data).
- Since r110/r111 builds (no raw msg) show NO abort, the abort
  requires OUR crafted raw message → the raw 0x4BF from r97/r103
  sender DID reach the handler (r104) — contradiction with 'M1
  never fired'? No: r104's abort was with the OLD entry-hook
  design (capture-first). r112 keeps the same design... but the
  abort at +0x18 means handler body ran PAST our capture without
  M1. That means THIS abort's message path did NOT go through our
  hooked entry — i.e. the aborting message is NOT our response.

## Refined conclusion
- Our index-14 response never crashes anything and never reaches
  the smu cnf handler: it lands in l4c_smu_read_sim_lrsp (stub
  redirected to htc_read_sim_lrsp_impl since r75 — which scans for
  IMSI shape into my_imsi... ALSO silent).
- Both L4C-side captures silent => the SIM task's response to our
  request contains NO IMSI-shaped bytes, or the read errors.
- The next observable: M-assert inside htc_read_sim_lrsp_impl (is
  IT called with our response?). One more instrumented build.

## State
- Phone: rolled back to r97 (in progress), stable expected.
