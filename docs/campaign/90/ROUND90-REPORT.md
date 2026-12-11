# Round 90 — r90 BUILT+FLASHED: Hook SAFE, Transition Timing Is the Last Variable (modem-ver-90)

## Build (all verified)
- Full patch set (r68d/70/75/81) + NEW smu_sim_read_cnf_handler entry
  hook @0x3d0954 → htc_cnf_entry_stub (capture→my_imsi, observe-only)
  + re-armed try_fill request (l4c_smu_read_sim_req).
- 4/4 branch sites decode-verified (entry, stub tail, lrsp redirect,
  CIMI BL); length invariant; sha 1ae5657f… matches PC copy.
- Build fixes this round: forward decls (implicit-decl error), gc
  dropped capture/stub → anchored in custom_test_func (3rd time
  gc-sections has done this — pattern now well-known).

## Flash + boot results
- Boot: READY, stable ≥15 min, NO exceptions (entry hook SAFE — the
  biggest crash risk of this round did not materialize).
- Transition 1 & 2 (kill rild): records activity restarted
  (SIMRecords disposing/recreating, 'IMSI == null') but ZERO
  'querying IMSI' lines this time.
- What the framework IS doing: UICC CARRIER-app probing via
  SIM_OPEN_CHANNEL (AID 6a82...) — all failing NO_SUCH_ELEMENT;
  rild answers with real card IO (logical channels work!).

## Reading of the evidence
- The R84 recipe's query depends on WHERE in the records-load
  sequence the live READY transition lands. This boot, the framework
  spent its window in carrier-app probing instead.
- ver-91: fire the transition EARLIER (at rild restart during boot,
  before records-load begins) so READY lands before the probe loop;
  alternatively suppress the carrier-app probe (it fails anyway).

## State
- Phone: r90 + rild v4, READY, stable. Image .bak chain intact.
