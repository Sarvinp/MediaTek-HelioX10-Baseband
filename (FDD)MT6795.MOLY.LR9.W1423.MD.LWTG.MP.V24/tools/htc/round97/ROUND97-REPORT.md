# Round 97 — r97 Flashed: Crafted 0x4BF Sent, But Capture Hook Watches the Wrong Task (modem-ver-97)

## Flash + boot
- r97 (direct 0x4BF sender: 6F07, idx0, size9, path 3F00 7F20,
  phb_send_ilm(0x66,0x4bf,...), single-shot ~T+6min) flashed clean.
- Boot: 1 exception early (dmesg rotated, class unknown but MD
  recovered; READY by T+8min). The crafted message did NOT kill the
  modem permanently — send path is safe.

## Transition tests
- T+8min kill: 0 queries (assert shifted the phase; kill landed on
  NOT_READY — recipe needs a fresh clean boot).
- Post-recovery kill: 0 queries (expected — outside boot window).

## THE DESIGN GAP found this round
- Our capture hook sits on smu_sim_read_cnf_handler (SMU/L4C side).
- A 0x4BF sent via phb_send_ilm routes its response to the PHB task:
  phb_IO_sim_read_cnf (@0x40f094 r95-build, LOCAL, 1520B) — which we
  did NOT hook. Even a successful 6F07 read would be invisible.

## ver-98 (final assembly)
1. Reboot (fresh boot for phase) — already scheduled.
2. New build: entry veneer on phb_IO_sim_read_cnf → capture (same
   naked-stub pattern as r90; site re-verified per fresh ELF).
3. Then: fresh boot → T+8min kill → query → my_imsi (if the crafted
   read succeeded and cnf scanned) → CIMI answers.

## State
- Phone: r97 + v4, READY, stable.
