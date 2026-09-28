# Round 64 — Route C Scoped; AT Access Confirmed Impossible; Handoff State (modem-ver-64)

## Findings
1. `ro.mtk_rild_read_imsi=1` / `ril.read.imsi=1` already set — rild's
   IMSI read path IS enabled; it uses AT+CIMI (MD-side, fails: smu-imsi
   buffer empty)
2. The AT+CIMI string in mtk-ril.so belongs to
   `readMccMncForBootAnimation` — boot-display path, same CIMI dependency
3. /dev/ttyC3 unusable even as root (ccci has no free MD-side AT port;
   all consumed by muxd) — device-side AT injection impossible
4. Fake IMSI = auth reject = still no service. REAL IMSI (EF 6F07)
   required.

## The definitive remaining plan (ver-65)
Patch mtk-ril.so's GET_IMSI handler to fetch EF_IMSI through rild's OWN
working SIM_IO machinery (rild serves framework SIM_IO via AT+CRSM
pass-through — proven working for a dozen EFs):
  1. Locate requestSIM_IO internal entry (string 'iccIO'/AT+CRSM builder)
  2. Locate GET_IMSI handler (dispatch table / RIL_REQUEST_GET_IMSI=15?)
  3. Redirect GET_IMSI: internally issue SIM_IO READ BINARY on 6F07,
     convert 9-byte EF -> IMSI digits (nibble-swap + parity algorithm),
     respond
Estimated: sizeable blind-ARM surgery; all primitives verified present.

## Alternative worth ONE test first (ver-65a, cheap)
Framework SIM_IO works ⇒ trigger an EF_IMSI read FROM THE FRAMEWORK:
AOSP's IccRecords CAN read EF_IMSI directly, but MTK's SIMRecords
override uses GET_IMSI. On READY, GsmSimRecords.loadFromSim may STILL
walk all EFs — it read SST/6Fxx... it never asked 6F07 (grep=0).
If a hidden switch exists ('persist.radio.*') to prefer EF-IMSI path,
it would show in mtk-ril strings: none found. => skip.

## Phone state (stable, valuable — do not lose)
- MD: r61l (r52b + pin-stub10 + pending-pw oracle→0)
- AP: rild v4 (getSIMStatus returns 2=READY)
- RESULT: SIM READY stable 25min+, framework attach machinery engaged,
  EF/SIM_IO fully working, IMSI = the single missing item.
- All images on PC; originals backed up (mtk-ril-orig.so, modem .baks).
