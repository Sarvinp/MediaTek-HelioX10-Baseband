# Round 126b — Radio log: NO CREG/COPS/PLMN activity AT ALL (modem-ver-126)

## Radio buffer scan result
- Zero +CREG, +COPS, PLMN-scan, ERAT lines in radio log. The ONLY
  RIL activity: PHB storage info queries (phonebook) and errors.
- The MD is not even attempting network search/registration — the
  RIL requests for registration state never get past SIM/PHB phase.
- Framework stuck in SIM-ready-but-no-operator loop; MD side does
  not initiate PLMN search because... the attach sequence requires
  the USIM session (opened), THEN IMSI read (driver, index 15),
  THEN network entry. If the driver's USIM session/read isn't
  happening, attach stalls before RF scanning begins.

## Re-reconciliation of the evidence
- Stock image + our NVD → EPHY assert loop: stock's USIM init also
  uses the same driver; it crashed EARLIER (EPHY checks happen at
  RF init, before USIM). Not comparable.
- The registration failure and the missing IMSI read may share ONE
  root cause: the USIM file/session initialization path is broken
  in this build tree for ADF-USIM files (the ISIM/USIM AID select
  failing = R80 finding: "framework never opens ISIM App-1 / app
  stuck DETECTED").
- The AID select failure is THE upstream blocker: without the
  USIM app session, neither 6F07 reads nor attach can proceed.

## ver-127 focus (no flash): AID select
- R80: requestOpenIccApplication sent app=0 (SIM app) only; ISIM
  app-1 never opened. The MTK custom request only opens app 0.
- Find WHY the USIM ADF select fails (NO_SUCH_ELEMENT from
  SIM_OPEN_CHANNEL attempts in radio log) — the SELECT by AID
  fails. The card HAS the app (ICCID reads fine from MF).
- Dump the AID the framework sends vs the AID the card expects
  (from AT+CRSM SELECT attempts in radio log).

## State
- Phone: r97 READY.
