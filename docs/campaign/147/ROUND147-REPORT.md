# Round 147 — Root-side binder access works; framework has NO
# IMSI anywhere; radio held OFF by records gate (modem-ver-147)

## User's three suggestions, tested
1. **Read SIM from device** — PARTIAL WIN: as `su 1000` (system
   uid) the identifier binders UNLOCK: `service call
   iphonesubinfo N` returns REAL data. ICCID confirmed via txn
   10/11 ("8998...", 20 chars = the card's ICCID). IMEI (txn
   1-3) returns a masked "83#646w7049". But **no IMSI in any of
   the 40 transactions** — the framework never loaded it.
2. **USSD** — impossible now: the framework holds the radio OFF
   (RadioPowerSv=false, VoiceRegist=2 searching) because SIM
   records never loaded; USSD needs registration.
3. **Stock image** — the paused slog (assert-gates).

## The raw-rild attempt
- Built a RIL-socket client (RIL_REQUEST_GET_IMSI=11, proper
  length-prefixed parcel). Connect works; the WRITE of the
  request body gets our process SIGKILLed — MTK rild hard-guards
  its socket (killed even for GET_SIM_STATUS, even permissive).
  radiooptions binary absent. Dead end for raw socket.

## The decisive structural fact
The MD knows the IMSI (AT+CIMI works). The framework never
REQUESTS it because SIM-records loading is gated on the USIM
AID (which is garbage 6A82 from the MD app-status). The radio
stays off → no registration → no bars.

## The unlock (next session, single patch)
Force the framework to load records WITHOUT the AID:
- make mtk-ril's CardStatus report AppType=SIM (1) instead of
  USIM (2) → framework builds SIMFileHandler → reads 6F07 via
  MF/DF_GSM path (no AID) → IMSI loads → radio powers on →
  registration → BARS.
- Patch located by: CardStatus response builder in mtk-ril
  (trace from pollSIMState 0x19d6c / isUsimDetect flag 0x67ad8)
  or, in the alternative, on the framework side
  (UiccCardApplication FileHandler selection).
- ALSO worth testing first (zero-flash): does the framework
  send GET_IMSI if we hand it an ICCID-only CardStatus? It
  already has ICCID... the gate is elsewhere. Next session
  decides by reading SimRecords log line " recordsToLoad=5"
  (from r146 dumpsys) — 5 records pending = load STARTED but
  stuck. Which record? EF_IMSI among them? Check logcat for
  the load sequence next session BEFORE any patching.

## State
- Phone: r97 READY. setenforce back to 1. testsim=0.
- Tools: r146.dex (RIL client), r146at.dex (AT client),
  C1/C2/C3 probes on /data/local/tmp.
