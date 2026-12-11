# Round 155 — The full answer: r97 cannot serve the IMSI at all;
# decision point reached (modem-ver-155)

## The chain of proofs (this session)
1. ITelephony$Stub txn map extracted from boot.oat (114 txns).
2. txn 76 iccExchangeSimIO binder call WORKS: fresh logcat shows
   our crafted call dispatching a REAL SIM_IO 6F07 READ BINARY
   (path 3F007F20) through RILC → channel 3 → to the MD.
3. The MD answers GENERIC_FAILURE for 6F07 — while serving other
   7F20 EFs (6fb7/6fad/6f38 → sw 91 34) in the same minute.
   ⇒ MTK MD design: EF_IMSI readable ONLY via the internal
   GET_IMSI path (AT+CIMI), which is dead on r97 (modem_error).
4. txn 72 iccOpenLogicalChannel: PKCS#15 AID → -1 (fail now),
   but **A0000000871002 opened successfully (channel=2)** — the
   card's real ADF-USIM AID is CONFIRMED = A0000000871002!
5. APDUs on that channel → SW 6881 (logical channel not
   supported by the card/MD combo) on every class byte.

## The complete picture
- Card AID = A0000000871002 (now known!).
- r97 MD: SIM IO works for normal EFs; EF_IMSI blocked by
  design; internal GET_IMSI dead (custom-build breakage).
- Therefore NO amount of framework/rild work can extract the
  IMSI on r97. The two real paths remain:
  A. STOCK MD (intact subsystem: answers CIMI and/or allows
     6F07) — needs the mipi:387 assert solved (caller-level
     hunt or the 2-nop base + PRISTINE EL08 already in place).
  B. Custom MD patch: repair the AT+CIMI/GET_IMSI response
     path (the r114+ stripped-substrate arc) — harder.

## Also gained
- Working txn map + full ITelephony binder knowledge — any
  future SIM interaction can be driven from root shell.
- The card responds to SELECT A0000000871002 (proof of the
  AID's correctness from the card itself).

## State
- Phone: r97 READY. No flash this session.
- IMPORTANT: channels opened via txn 72 may linger — reboot or
  iccCloseLogicalChannel(txn 73, channel) to clean up if needed.
