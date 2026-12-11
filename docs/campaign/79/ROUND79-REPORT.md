# Round 79 — Arg-Matrix Build Flashed; Phone Offline Mid-Test Again (modem-ver-79)

## ver-79 executed (Plan B folded into arg-matrix after AP-side survey)
- AP-side rild v5 survey: the AT+CIMI string in rild rodata has ZERO
  references in live text/GOT/rw dumps (R69 gdb ground truth) — the
  GET_IMSI sender composes its AT string at RUNTIME; string-level
  patching impossible without deep .so RE.
- PIVOT to ver-80's cheap plan inside ver-79: ARG-MATRIX on
  l4c_smu_read_sim_req (6 combos: src 0/1, path full/root/NULL,
  access 0/1, control idx 22) rotating each fire (every 64th status
  call, ≤48 fires/boot). r78 oracle semantics: our-file assert = a
  combo GENERATED a response; my_imsi_valid = pattern found = WIN.
- Built (sha 32e16bf8), all patches verified, flashed R79-INSTALLED,
  rebooted.

## Test interrupted AGAIN
Phone went offline ~T+8min (3rd spontaneous USB/Android drop; pattern
now correlates with our activity-test phases — possibly the phone's
USB/charger state rather than modem: r79 was idle-stable at that point,
no CIMI forced yet). Recovery watcher armed (20 min).

## On reconnect (auto)
1. Read dmesg for custom_imsi asserts (arg-matrix oracle)
2. If assert or imsi prop set → proceed accordingly
3. Force CIMI cycle for the full chain test

## Files
- D:/htc-modem/modem-ver-79/: img + custom_imsi_thunk.c
- Server: committed tree state r79 source
