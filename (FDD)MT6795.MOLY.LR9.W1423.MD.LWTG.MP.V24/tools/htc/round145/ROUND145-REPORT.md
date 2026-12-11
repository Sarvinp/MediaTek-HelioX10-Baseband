# Round 145 — Source-tree lookup: mml1_rf_mipi.c internals are
# NOT in the tree (modem-ver-145)

## Findings
- No mml1_rf_mipi.c anywhere in the MOLY tree (only
  mml1_custom_mipi.c = 80-line stub + mml1_rf_custom_func.c = 85
  lines, neither contains 'curr_rat_mask' or MIPI table logic).
- 'mml1_mipi_ctrl' symbol: zero hits in all sources/headers.
→ mml1_rf_mipi.c is HTC/MTK proprietary binary-only (same status
as ephy_rf_error_check.c). The stock asserts come from code we
cannot read as source. Binary-only analysis remains.

## Where this leaves the stock route
Three surgical assert nops applied (85, 387@0x2354c4,
387@0x697032); the 387 message persists from an as-yet-unfound
emitter. The emitter writes (file,line) into the EE dump via a
path none of the nopped sites feed — most likely a table-driven
check loop (init-time registered checks) whose FAILURE path is
data-driven. Hunting it further = deep binary RE with the same
per-iteration flash cost.

## Cost-benefit at this point
- Stock route: still promising in principle (intact SIM
  subsystem), but every assert gate costs a full flash+boot+T+8
  cycle, and the check family is table-driven (unknown depth).
- Custom route (r97): STABLE, holds bars-capable RF, has IMSI
  machinery armed — blocked ONLY on the AID (framework needs a
  real AID to route SIM_IO; MD-internal read path broken in
  stripped build).

## Recommendation
Pause the stock-nop slog. Two concrete moves:
1. (cheap, no flash) mtk-ril.so static RE: find where it builds
   the AID for SIM_IO SELECT — if we can hardcode the AID there,
   r97 + framework reads 6F07 by AID → IMSI → bars. All on the
   PC side until a single controlled r97+patch flash.
2. (cheap, no flash) hunt a PC/OTG SIM reader option for the
   card's AID directly.

## State
- Phone: r97 restored (booting). EL08 pristine in place.
