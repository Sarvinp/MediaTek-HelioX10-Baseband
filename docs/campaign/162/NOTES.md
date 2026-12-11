# Round 162 analysis notes (modem-ver-162)

## Discovery: force-USIM was never in r160/r161
The force-USIM patch (@0x4e4eea) was applied to the r97 IMAGE
only. r160/r161 are source builds (m remake) — the patch is
NOT in them. The r162 plan "test without force-USIM" is
moot: current build never had it.

## Radio-log survey (r161c, current boot)
- RadioManager loops: "ICCID for phone 0 is <empty>; ICC read
  not ready; RILD initialize not completed, wait 200ms"
  — the AP-side SIM stack is waiting for RILD init to
  complete, which never does.
- gsm0710muxd starts and respawns (PIDs 14073/14137/14142/
  14231 — four instances, normal for mux channels).
- No CARD_INSERTED / card_status events at all: MD has never
  signaled SIM presence to AP.

## Meaning
SIM NOT_READY is MD-side: the modem never completes SIM init
(EF read phase). The DSP table work fixed the assert wall,
but the SIM init chain still doesn't run to completion.
Candidates (ordered by cheapness to test):
1. The runtime 387 check at T+888s aborts SIM/RF init just
   before completion — suppress the runtime 387 record (EE
   resolver hunt) and see if SIM comes READY in the quiet
   window after 888s.
2. Missing NVRAM items (SIM phase needs NVRAM reads that
   fail silently in custom builds — r50 registered WITHOUT
   SIM present though...).
3. MD SIM driver + HTC USIM AID: EF_IMSI read fails
   GENERIC_FAILURE (r155) — but that's AFTER READY, not
   before. NOT_READY is earlier: card detect/atr phase.

## Next probes (this round)
A. Watch dmesg for SIM/card lines around boot + at T+888s
   (the 387 moment): does SIM init restart/abort there?
B. Confirm whether MD even sees the card: grep ccci/desense
   logs for SIM hot-plug.
