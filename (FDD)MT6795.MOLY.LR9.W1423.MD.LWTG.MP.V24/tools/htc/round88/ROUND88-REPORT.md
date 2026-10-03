# Round 88 — Bars Question Resolved (No Real Service); PHB Handler EF Table Decoded (modem-ver-88)

## The "I have bars" check (evidence)
- dumpsys telephony.registry: mServiceState=1 (OUT_OF_SERVICE),
  mSignalStrength=99 (none), mDataConnectionPossible=false
- Screenshot captured: screen BLACK (off) — no visual verification
  possible; user indicated Wi-Fi icon + what looks like cellular bars
- Verdict: the visible bars = Wi-Fi indicator (+ possibly cached
  cellular icon). There is NO cellular service yet — the goal
  (registration + real signal) is still ahead.

## PHB handler decode progress
- phb_read_usim_handler: msg[5] ∈ 8..14 → tbb jump table → EF
  descriptors {11,12,13} + record-range checks (r3+0x409/0x40a) —
  these are PHONEBOOK stores (ADN/EMAIL/ANR family), not arbitrary EFs
- => reading 6F07 requires phb_issue_IO_read's DIRECT argument shape
  (file id/path/len at @0x4104d4) — one more disasm level (next
  session's first task)

## Plan status (unchanged core)
1. Decode phb_issue_IO_read args → craft 6F07 READ BINARY call
2. Redirect l4c_phb_read_usim_lrsp stub → capture (r75 trick)
3. CIMI answers (r81 handler ready) 4. R84 live-transition recipe

## State
- Phone: r81 + v4, READY, stable; screenshot saved
- Committed
