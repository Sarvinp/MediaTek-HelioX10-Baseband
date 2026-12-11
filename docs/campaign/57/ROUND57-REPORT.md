# Round 57 — SIM Chain FULLY Mapped; Spoofs Insufficient; Ball Now in AP Court (modem-ver-57)

## Probe ladder (all UDF, all decisive)
| # | target | result |
|---|--------|--------|
| R57 | rmmi_cpin_hdlr | CALLED (AP polls CPIN) |
| R57c | l4c_sim_status/app_status_update_rind | SILENT (status= failure-path only; app= never) |
| R57d | l4csmu_start_cnf_hdlr | CALLED — SMU start CONFIRM arrives |
| R57e | l4c_sim_startup_info_ind | CALLED (LR=+0x73 = SUCCESS branch!) |
| R57f | EIND:2 branch in phb_startup_finish | SILENT — branch not taken |
| R57g | force EIND:2 branch | no state change |
| R57h | EIND:2 + CPIN READY spoof | no state change |

## Conclusions
1. MD SIM machinery: 100% healthy — SMU start cnf SUCCESS runs the full
   notification chain (usim_type_rind, startup_info_ind, PHB finish)
2. Live AT traffic: AT+ESIMS=1 (inserted), EIND 64/128 (modem/boot ready)
   — but no EIND: 2 observed reaching rild
3. Forcing EIND:2 + CPIN=READY does NOT flip AP state — mtk-ril (HTC build)
   derives APPSTATE from another source (vendor unsol/SIM struct), which
   needs AP-side (rild lib) reversing — a NEW workstream

## The bars chain status (end of this session)
```
RF config / band scan        ✅ healed (assert 8-21min, survives)
Network camping / search     ✅
MD SIM session (EF/CHV/SMU)  ✅ fully proven
SIM state -> AP (rild)       ❌ rild's app-state source unidentified
attach / service / bars      ❌ blocked by the above
```

## Next session options
A. Reverse mtk-ril AP lib (/system/lib/libmtkril.so): find what writes
   APPSTATE_DETECTED (e.g. handler for '+ESIMSAPP'/vendor msg) and what
   condition would produce READY — then satisfy it from the MD side
B. Try AT+ESIMFINE / AT+ESIMR / other MTK vendor SIM queries against the
   MD to discover which one returns app-state data
C. Accept DETECTED but test whether MANUAL network selection (UI) forces
   attach despite SIM state (some stacks allow limited service)
