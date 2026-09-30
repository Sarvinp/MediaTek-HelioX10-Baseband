# Round 81 — NEW IMSI SOURCE: EMM USIM Instance (static RAM); r81 Flashed & Stable (modem-ver-81)

## The discovery
- Traced CEmmUSIMSrv::get_imsi → reads 9 IMSI bytes at instance+14
- Found the STATIC instance address via emm_class_renew's ctor table:
  **CEmmUSIMSrv object @ 0xf319ca3c** → IMSI at 0xf319ca4a
- EMM is ENGAGED on this build (app auth + data-reg polls) — the EMM
  layer holds a live USIM context the SMU cache never saw.

## r81
- Thunk SOURCE 1: direct read of instance+14 (no calls, no 'this'
  plumbing, no SMU dependency); Sources 2/3 = lrsp capture + SMU cache
  as fallbacks; arg-matrix removed (proven dead)
- Built (sha bb451b56), stub redirect intact, flashed, stable:
  READY, 0 exceptions across boot + 3 forced cycles

## Test status (honest)
- The framework's IMSI query timing kept missing our capture windows
  this session ('imsi = null' loads without the query event landing in
  the visible log). No failure evidence — the money-shot observation
  (query fires → thunk reads EMM IMSI → +CIMI digits →
  gsm.sim.operator.imsi populated) is PENDING one good cycle.
- Also noted: framework never opens ISIM app (App 1) — MTK's custom
  OPEN_ICC_APPLICATION only ever sends application=0 (R80 finding
  stands; ISIM route closed by design).

## Next session (single decisive observation)
Force CIMI (kill com.android.phone, repeat until 'querying IMSI'
appears), then IMMEDIATELY read gsm.sim.operator.imsi +
gsm.operator.alpha + dumpsys telephony.registry (mServiceState).
If digits appear → the IMSI saga ends → registration watch →
rxlevel fix → BARS.

## Artifacts
- D:/htc-modem/modem-ver-81/: img + custom_imsi_thunk.c
- Phone: r81 + rild v4 (current, stable)
- Committed
