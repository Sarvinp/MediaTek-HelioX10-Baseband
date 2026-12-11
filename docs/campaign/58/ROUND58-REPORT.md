# Round 58 — rild Flow Reversed: AT+EPIN + the [1317] Busy Flag (modem-ver-58)

## AP-side reversing (mtk-ril.so pulled & analyzed)
- rild's `getIccApplicationStatus` flow (strings @0x5e0xx):
  `AT+ESIMS` (insert) → `AT+EPIN=%d,0,0` → parse `+EPIN:` → app state
- rild PARSES `+ESIMAPP:`/`+ESIMS:`; `+EIND: 4/8` logged as "Unhandled URC"
  (our forced EINDs ignored)
- MD has `rmmi_esimapp_hdlr` + `l4c_sim_app_rind` ('+ESIMAPP: %d, %d') —
  BOTH PROBED SILENT (r58): never queried, never pushed

## The EPIN decode (rmmi_epin_hdlr 0x3b2de4)
```
l4c_smu_get_pin_type_req(slot, &pin_type):
    if [g+1317] == 0: return 0          <- fast path
    else: pending-password dance; return 1
EPIN handler: ret==0 => answer code 10 (READY!) + SUCCESS
              ret!=0 => full arg-parse flow (needs valid PIN args)
```
- `[g+1317]` = SMU session flag, SET TO 1 by l4csmu_start_cnf_hdlr (runs,
  proven r57d/e) and apparently never cleared in our flow
- => AT+EPIN can never take the READY fast path => rild app state parks

## Test results
- r58 (probes): esimapp query/push both dead — app state rides EPIN
- r58b (CPIN return-OK spoof): no change (rild uses EPIN, not CPIN!)
- r58c (stub pin_type_req → always 0): REGRESSION — sim.state=ABSENT
  (same function feeds the ESIMS insert check; stub also never writes
  pin_type out-param). REVERTED to r52b.

## Correct next patch (ver-59)
NOT the function stub. Instead, clear `[g+1317]` at the right moment:
- Site 0x3948a4 in l4csmu_start_cnf_hdlr writes 1 (mov r3,#1 @0x39489e):
  change to write 0 — but only AFTER startup completed (that write happens
  on the success path; writing 0 keeps 'not busy' semantics).
  => EPIN fast path answers READY with pin_type=[sp] untouched (stale ok).
  Risk: [1317] may gate other flows (the 6 write sites suggest lifecycle);
  watch for regressions (ESIMS uses [g+1317]? — r58c ABSENT hints the
  insert check reads it via the same fn, so keep fn INTACT and only
  neutralize the start_cnf set).

## Phone: r52b (stable) restored after revert.
