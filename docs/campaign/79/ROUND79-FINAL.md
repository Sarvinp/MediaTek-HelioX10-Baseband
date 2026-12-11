# Round 79 FINAL — Arg-Matrix Silent: SMU read_sim Not Callable From Our Context (modem-ver-79)

## Test (post-replug, multi-hour uptime boot + forced cycle)
- CIMI query fired ('Exception querying IMSI' → GENERIC_FAILURE)
- ZERO custom_imsi asserts => NONE of the 6 argument combos produced
  a response. l4c_smu_read_sim_req requires internal protocol state
  (active SMU context) that doesn't exist outside the dead init flow.
- Also learned: the offline episodes = USB-only drops (Android uptime
  continued through them; phone didn't reboot).

## IMSI campaign final state (Rounds 69–79)
Everything except the final data source works:
  chain framework→rild→MD CIMI→(our code)→response ✅
  SMU cache ✅ located (empty, filler dead)
  response handler ✅ located+redirected (never invoked)
  read request API ✅ identified (not callable externally)
REMAINING DATA SOURCES for the real IMSI (ver-80 menu):
  1. Framework ISIM path: card exposes APPTYPE_ISIM (DETECTED);
     IsimUiccRecords reads its own EFs via the WORKING SIM_IO —
     if its EF set includes an IMSI-bearing file, enabling/finishing
     the ISIM app session gives the framework an IMSI without CIMI.
  2. rild getIMSI handler binary surgery (entry still unmapped).
  3. MTK mdlogger full capture → watch what the STOCK flow would do
     (needs the config arc from R51).

## Recommendation for next session
Option 1 (ISIM) is the only path using exclusively PROVEN-WORKING
machinery (SIM_IO + framework app logic). Start there: why is the ISIM
app stuck at DETECTED (the CCHO NO_SUCH_ELEMENT from R71) — fix that
channel-open and the framework may fetch IMSI itself.

## State
- Phone: r79 (harmless), READY, stable; r75b fallback ready
- All committed (868c135)
