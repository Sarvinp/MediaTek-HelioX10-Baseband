# Round 52 — GGE Data Completed: Assert Pushed to 21min; TRUE Blocker = SIM (modem-ver-52)

## Ports (commits a463dce, da07fcd)
- GGE TX DATA ANT rows 7-11 from stock (all 4 bands, multi-subband arfcn:
  GSM900 = 38/124/975 = lo/hi/EGSM) — R48 events referenced rows 7-11 that
  were NULL in our tables
- GGE RX DATA rows 3-9 from stock (ASMx5 + ANTx5 layout)
- Stock GGE struct: subband = u16 arfcn + u16 addr + u32 data = 8B; row 48B;
  PA_G8 = 0x30000000 (u32) confirmed byte-exact vs source

## r52b results (phone)
- Assert pushed from 3-12min to **21 minutes** — each completed family moves
  the DSP walk deeper; pattern continues
- **Registration SURVIVED the assert** (voice regist 2 after the MD exception)
- SignalStrength still 99

## PIVOTAL DISCOVERY (changes the target)
- mServiceState parses as state=1 = **OUT_OF_SERVICE** ('home' was only the
  roaming indicator; voice 'regist 2' = searching, not attached)
- THE PHONE HAS NEVER BEEN IN SERVICE — because the **SIM is NOT_READY**:
  no IMSI → no MM attach → no service → no bars, by 3GPP definition
- BUT the AP reads the SIM fine: ICCID 89981109000067608823 (IR-MCI!),
  EF_ECC records parsing, CARDSTATE_PRESENT — SIM hardware works; the MD's
  SIM state machine never completes (the original project issue fix2 works
  around, not fixes)

## Bars chain — corrected
```
RF config survives       ✅ (assert now at 21min)
Network search/camping   ✅
SIM READY → attach       ❌ THE blocker (SIM state machine stalls in MD)
Service (state 0)        ❌ follows SIM
RSSI/bars                ❌ follows service
```

## Next (ver-53): the SIM init state machine
1. MD-side: trace SIM/USIM init task state (STK/CCCI sim debug, sim_on/off
   AT+CPIN?, /proc ccci sim nodes) — find the stall point
2. Compare stock vs ours in sim driver sources (custom/modem/common? sim/
   module paths) — this project started BECAUSE of this bug; now it's the
   last thing between us and bars
3. AT+CPIN? / AT+CRSM via ccci_at to see MD's own view of SIM state
