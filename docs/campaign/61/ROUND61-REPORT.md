# Round 61 — THE BREAKTHROUGH ROUND: SIM READY Achieved (modem-ver-61)

## THE WIN
**rild patch v4** (mtk-ril.so @0x18bb6: `mov r0,r4` → `movs r0,#2`):
getSIMStatus's return value IS the card-state code the J layer trusts.
- return 0 → ABSENT (probe)
- **return 2 → READY** ← FIRST TIME IN PROJECT HISTORY
- Framework accepted: `setExternalState READY`, SST read (112 services!),
  IMSI queries fired, attach machinery engaged.

## Supporting map (this round)
- EPIN/pin chain fully reversed; rild never reaches EPIN (R60) — its
  GET_SIM_STATUS return value is the sole state source → v4 patch
- MD oracle chain: [smu_ctx+19] pending-pw byte → get_pending_password_id
  → pin_type_req → EPIN/CPIN; forcing any single node ≠ enough (r58-r61l)
- IMSI: r61k UDF probes prove EF_IMSI read NEVER ISSUED by MD (usim read
  family: iccid/pl/ad/service_table/msisdn/ecc — no IMSI reader! IMSI only
  via sim_get_ps_info → sim_read_imsi, which never triggers)
- Framework SIM_IO works perfectly (EF 6Fxx reads, sw 0x91xx) — but never
  reads 6F07 itself

## Current state on phone
- MD: r61l (r52b base + pin stub10 + oracle→0; assert ~21min family)
- AP: rild v4 (READY forced)
- SIM: READY ✅ stable across re-polls
- Remaining to bars: GET_IMSI (AT+CIMI) still GENERIC_FAILURE because the
  MD's SMU IMSI buffer is never filled (EF_IMSI read never issued MD-side)

## Next (ver-62) — two candidate routes to IMSI
A. Trigger sim_get_ps_info chain: find its caller condition & ungate
   (the PS-info request should come from protocol once SIM usable)
B. Inject IMSI into the MD answer path: framework's SIM_IO channel can
   read EF 6F07 — either patch rild's GET_IMSI handler to answer via
   SIM_IO/CRSM data, or feed the MD's smu imsi buffer from the EF cache

## Files: mtk-ril originals + v1-v4 on PC (ver-61/), scripts committed.
