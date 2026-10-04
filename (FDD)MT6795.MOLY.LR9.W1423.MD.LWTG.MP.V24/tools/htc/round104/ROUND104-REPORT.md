# Round 104 — r103 Data Abort IN smu_sim_read_cnf_handler; Rolled Back (modem-ver-104)

## What happened
- r103 flashed (L4C-routed 0x4BF send). Booted, but MD hit
  exception type(4) DATA ABORT at T+10.7min, fatal code2 = 0x3D0975
  = INSIDE smu_sim_read_cnf_handler (+0x21) — the handler our r90
  entry hook watches!
- Rolled back to r97; phone recovering.

## Interpretation (this is actually PROGRESS)
- The L4C-routed 0x4BF DID get a response — routed to the smu cnf
  handler — for the FIRST TIME the hook path was EXERCISED.
- The crash: our r90 entry hook (push {r0-r3,lr} / bl capture /
  pop / replay push/sub / b back) runs at handler entry — but this
  handler TOO may be entered from a context with different
  constraints, OR our capture's memory scan (96B of msg) read past
  an invalid para pointer (data abort = memory access, consistent
  with scan reading a bad pointer).
- Most likely: the cnf arrived with r1=para as a valid local_para,
  but our hook ALSO runs for OTHER messages that share the entry
  path (the hook is at function entry = ALL its invocations), and
  one of those had r0/r1 shaped differently than expected.

## ver-105 plan (surgical)
- Make the capture DEFENSIVE: validate para pointer range before
  reading (only touch para if 0x1000 < para < 0x800000), wrap the
  scan in that check. One-line change in htc_sim_read_cnf_capture.
- This preserves the win (response reached the right handler!) and
  removes the crash vector.

## State
- Phone: rolled back to r97, rebooting.
