# Round 59 — Flag-Clear Tested; Combination Reverted; Stable Base Restored (modem-ver-59)

## Tests
- r59 ([g+1317] clear at start_cnf success): boots clean, NO regression,
  but SIM still DETECTED — the flag alone is not EPIN's blocker (or another
  of the 6 write sites re-sets it: l4c_sim_security_check 0x394456,
  sim_error_ind_hdlr, l4c_init_context...)
- r59b (flag-clear + CPIN ret-OK + EIND:2 combined): DESTABILIZED boot —
  adbd wedged, sim.state=ABSENT. Phone recovered (user confirmed Android
  fine; adb restored after USB replug). REVERTED.

## Recovery (verified)
- r52b flashed, md5-verified ON PHONE before reboot (628cf40737c4e243...)
- After reboot: boot_completed=1, NOT_READY (normal r52b state), 1 exception
  (normal rhythm), search cycling — STABLE BASELINE RESTORED

## Lesson (again): one change per flash. The r59b combo violated it.

## State of the EPIN hunt
- rild asks AT+EPIN; READY fast-path needs l4c_smu_get_pin_type_req()==0
- [1317]==0 alone insufficient → the REAL blocker is deeper in
  l4c_smu_get_pending_password_id (0x3d20bc) — the true state oracle
- NEXT (ver-60): UDF-probe l4csmu_get_pending_password_id + disasm its
  answer sources; OR probe which of the 6 [1317] write sites executes last
  (UDF each) to find who re-sets the flag after our cleared value
