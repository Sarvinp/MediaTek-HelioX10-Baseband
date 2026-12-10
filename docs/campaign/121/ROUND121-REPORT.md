# Round 121 — r120 (index 15): Same Data Abort in smu handler (modem-ver-121)

## What happened
- r120 (index 15 = 6F07) flashed. Data abort @0x3d096d (smu handler
  +0x18) at T+12.6min — same site as r104/105/112/117.
- Query had fired earlier (GENERIC_FAILURE at T+8 watch window).
- Rolled back to r97; phone recovering.

## Interpretation — BOTH indexes now tested
- index 14 (6F05, EL): r116 dump = 0xFF fill, no crash at read time
- index 15 (6F07, IMSI): data abort in smu handler at response time
- The ABORTS are not index-specific: they occur when ANY 0x4BF
  response routed to the L4C cnf handler arrives while the handler
  processes it — i.e. the handler is fragile to our request's
  response STRUCTURE (it dereferences fields valid only for ITS OWN
  enum'd requests that went through l4c_smu_read_sim_req's OWN
  routing... which is exactly what we used).
- Contradiction remains: r90/95 (same request API) were stable.
  Difference: r90/95 had try_fill WITHOUT the r117 header-window
  dumper... r120 still has the dumper (from r117). The dumper
  dereferences data-12 (header) — if data points near a page start,
  data-12 crosses into unmapped → DATA ABORT IN OUR DUMPER, PC in
  handler region? No — abort code2=0x4000109 = fault address
  0x4000109, not near our code. data-12 for a data ptr of 0x4000115
  = 0x4000109 → THE DUMPER FAULTED dereferencing data-12 where data
  = 0x4000115 (an IO-range pointer, not RAM!).
- ROOT CAUSE (finally): some cnf deliveries pass data = 0x4000115
  (register-space address). Our r117 dumper (and r115's data deref)
  touches it → abort. r111 (no dumper) was stable with index 14.
- FIX: restore the r105-style guard on the DUMPER (data range
  check before deref), keep index 15.

## ver-121
- Add guard: if ((u32)data < 0x40000000 ? RAM-low check : skip) —
  simply: only dump when 0x1000 < (u32)data < 0x800000 (RAM range);
  else skip silently.

## State
- Phone: rolled back to r97, boot in progress.
