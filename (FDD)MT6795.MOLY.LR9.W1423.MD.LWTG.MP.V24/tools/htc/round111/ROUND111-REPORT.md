# Round 111 — Index-14 via Safe Path: Query Fired, Still Empty; Need Observability (modem-ver-111)

## Test result
- r111 flashed (try_fill → l4c_smu_read_sim_req(0, 14, ...) = the
  driver's own IMSI index over the proven-safe request path).
- Boot stable; T+8min query fired (full RILJ chain); answer still
  GENERIC_FAILURE — caches empty.
- Rolled back to r97; phone READY.

## Where the campaign stands (honest map)
- Request: our code issues the driver's own indexed read for IMSI —
  correct index (14, from usim_ef_info layout), safe path, no crash.
- Response observability: ZERO. We cannot currently see whether the
  read succeeds, fails, or returns data — the r90 capture is silent
  by design and we removed all assert instrumentation.

## ver-112 (next): ONE-SHOT ASSERT OBSERVABILITY
- Re-add the R74-proven assert technique INSIDE
  htc_sim_read_cnf_capture: on first invocation, kal_assert with
  filename marker → dmesg trace → MD resets (accepted cost).
- Also assert on my_imsi_valid set (second marker) — tells us if
  any capture ever matched.
- Two boots max: (1) does the capture run after our index-14 read?
  (2) if yes, does it ever match?
- This converts the invisible pipeline into a measured one before
  any further mechanism changes.

## State
- Phone: r97 + v4 (rollback), READY after boot.
