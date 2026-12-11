# Round 93 — file_idx=23 Suspicion Raised; Server Build Wedged (modem-ver-93)

## Investigation
- R92's failure (query fired, all tiers empty) focused suspicion on
  the re-armed request: l4c_smu_read_sim_req(0, file_idx=23, ...).
  If 23 is NOT the SIM_FILE_IMSI enum value, we have been requesting
  the wrong file since R72 — which would explain EVERYTHING (empty
  SMU cache, empty capture, GENERIC_FAILURE answers).
- sim_file_index_enum definition not found in-tree (generated
  header); ground truth = disasm of a KNOWN IMSI read call site
  (legacy 2G init) to read the constant it passes.

## Blocker hit
- Server build tree has a build RUNNING/WEDGED since 18:08 (stalled
  at 'custom' module 30+ min; not started this session). ELF/bin
  absent mid-build => no disasm possible until it completes or is
  cleared. NOT touched (careful mode: no interference with unknown
  processes on the shared server).

## Next (ver-94, once tree is free)
1. Disasm legacy init's l4c_smu_read_sim_req call for IMSI → get
   true file_idx constant.
2. Also grab src_id constant (0 may be wrong too).
3. Re-arm try_fill with correct constants; rebuild; reflash;
   T+8min recipe test.

## State
- Phone: r90 + v4 (untouched, stable — flashed image independent of
  server tree state).
