# Round 97-run — Direct 0x4BF Send: No Crash, No Capture Yet (modem-ver-97)

## Flash + boot
- r97 flashed cleanly. Boot: READY, mostly 0 exceptions (1 transient
  known-class). The crafted message did NOT assert the SIM/PHB task
  => message format is well-formed (size/fields/path accepted).

## Results
- imsi prop: empty after 15 min + post-query.
- The T+16min kill (late) fired 0 queries — recipe window is T+8.

## Analysis (why no capture yet)
1. The 0x4BF response lands in the PHB task at phb_IO_sim_read_cnf
   (@0x40f094, 1520B) — our capture hooks sit on the SMU side
   (smu_sim_read_cnf_handler) and the lrsp stub. Neither sees PHB
   responses. Need an entry hook on phb_IO_sim_read_cnf.
2. phb_send_ilm(0x66, ...) — dest 0x66 must be verified as the SIM
   task queue; if the source module isn't registered the msg may be
   dropped silently.
3. try_fill runs in whatever task context calls it — the ILM send
   from an unregistered source could be refused.

## ver-98 plan
- Entry veneer on phb_IO_sim_read_cnf (pattern proven on
  smu_sim_read_cnf_handler) — capture ANY response arriving there.
- Verify phb_send_ilm dest 0x66 & src registration (disasm
  phb_send_ilm @0x40d4e4).
- Fire query at exactly T+8min.

## State
- Phone: r97 + v4, READY, stable. Crafted-send safety validated.
