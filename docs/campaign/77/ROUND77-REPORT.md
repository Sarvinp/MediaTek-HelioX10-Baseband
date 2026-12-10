# Round 77 — TRUE lrsp CONTRACT DECODED; r77 (final-signature build) flashed; phone dropped offline mid-test (modem-ver-77)

## The Option-A win (cheap and decisive)
- No pointer tables reference the lrsp slot; direct-BL scan found ONE
  call site: `sim_read_cnf_hdlr @0x38d16a`
- True contract decoded from the caller:
  `l4c_smu_read_sim_lrsp(r0=[sp+12] peer, r1=[r4+8] u16 len,
                         r2=r4+10 DATA POINTER, r3=[r4+272] flag)`
  => the read payload arrives in **r2** (pointer), length in r1 —
  our r75b/r76 read r0 (NULL) because the contract was different.

## r77
- Impl signature fixed: scan data[r2] for r1 bytes, find IMSI pattern,
  store to my_imsi; CIMI thunk serves it. All previous patches intact.
- Built, packed (sha cdf0ba8a), stub redirect + BL retarget verified
  by objdump, flashed OK, rebooted.

## Test interrupted
- The T+9.5min watcher captured... then the phone went `offline`
  (same spontaneous USB/Android drop as the R72 incident — r77 was
  installed and rebooting normally at that point, no write in flight).
- Recovery watcher (30 min) armed; when the device returns: read
  sim state + imsi prop + radio log for the CIMI cycle outcome.

## Next (auto-continue per user instruction)
- ver-78: evaluate r77 result (IMSI digits? which line?). If CIMI now
  answers digits → watch registration → rxlevel fix → bars.
  If still error → assert-diag the new signature path (r2==0? len<9?).
- Phone currently: r77 installed (status of boot unknown until USB back)
