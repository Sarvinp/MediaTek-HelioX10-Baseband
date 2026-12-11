# Round 109 — r108 Crash: SAME abort as r105 (sender, not registry) (modem-ver-109)

## What happened
- r108 flashed (registry 6F07 + r97 sender still active). Crash at
  T+11.7min: data abort @0x3d096d — IDENTICAL to r105's fault.
- Diagnosis: the crash is the r97 SENDER's L4C-routed 0x4BF
  response hitting smu_sim_read_cnf_handler with a raw-shaped
  message (proven in r105-106 analysis) — the registry patch never
  got a clean chance to act. My mistake in build design: I kept the
  dangerous sender alongside the registry patch, coupling an
  unproven-safe component to the new one.
- Rolled back to r97; phone READY.

## ver-110 (the clean test)
- Registry patch (6F07 in usim_ef_info) ONLY.
- REVERT the try_fill sender to a no-op (no 0x4BF send at all).
- Result isolated: if the USIM init reads registered files, IMSI
  may land in driver caches WITHOUT any message from us. CIMI
  (3-tier, reads my_imsi/EMM/SMU) then probes those caches.
- If still empty: the registry is not the read driver — next would
  be reading usim_ef_info consumers' disasm to find who walks it.

## State
- Phone: r97 + v4 (rollback in progress), stable expected.
- Server: r108 committed for forensics.
