# Round 127 — SMOKING GUN: Framework Selects AID = 0x6A82 (Error SW as AID!) (modem-ver-127)

## The smoking gun (radio log, 165 OPEN_CHANNEL attempts)
```
requestSIM_OpenChannelWithSw: Select AID: len = 4 6a, 82
Select AID AT-CMD failed → NO_SUCH_ELEMENT → retry loop
```
The framework selects an "AID" of **`6A 82` — literally the SW1SW2
'File not found' error code passed as the AID**. The USIM app's
real AID was never read (EF_DIR app-list read failed or was never
done on this build), so the AID variable holds error residue.

## Why this matters — THE actual blocker
The UiccCard app-open loop burns forever on this garbage AID.
The USIM app session never opens → no ADF-USIM → no EF_IMSI read
by the driver → no IMSI → no attach → no bars. THIS is the true
upstream blocker, upstream of everything we chased in r103-125.

## The fix candidates (ver-128+, no flash needed — all AD-side!)
1. **Fix the AID source**: find where MTK RIL reads the USIM AID
   (EF_DIR via SIM_IO at UICC init) and why it got 6A82. Possibly
   a read of 2F05 (EF_DIR) that failed silently — check requestSIM
   IO logs for 2F05.
2. **Skip USIM app open entirely**: MTK property to force 2G SIM
   mode (no AID select): check ro.mtk paths / sim migrate props.
3. **Hardcode the card's real AID**: read the AID ourselves (via
   a working SIM_IO path or from the card's EF_DIR — the AID is
   usually printed by AT+CCHO tests / known from ICCID prefix),
   inject into the framework's app struct via a patch.

## Immediate next diagnostic (no build)
- Scan radio log for the ORIGINAL AID acquisition: grep for AID
  assignment at UICC init (first SIM_OPEN_CHANNEL after boot and
  what AID it carried the FIRST time).

## State
- Phone: r97 READY (stable throughout — all these are AD-side).
