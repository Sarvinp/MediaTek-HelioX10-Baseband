# Round 146 — mtk-ril AID RE: mechanism found, real AID still
# external (modem-ver-146)

## Confirmed by RE (mtk-ril-orig.so)
1. requestSIM_OpenChannel (0x3efb8) formats AT+CCHO="%s" — the
   AID comes FROM THE FRAMEWORK's request, rild doesn't invent
   it. The framework's CardStatus.applications[].aid is garbage
   because it's copied from the MD's app-status where the
   'Select AID: len=4 6a,82' log shows the buffer holds the
   ERROR STATUS WORD (6A82=file-not-found) instead of a real
   AID — the MD stored a failed-SELECT SW as the AID.
2. Framework SIM IO WORKS on r97 right now: ICCID (EF 2FE2,
   under MF — no AID needed) reads fine; spn=IR-MCI read fine.
   ONLY AID-dependent (ADF-USIM) reads fail. The single missing
   byte-sequence on this device = the card's real AID.
3. Exports found: pollSIMState (0x19d6c, GET_SIM_STATUS driver),
   isUsimDetect (.bss flag @0x67ad8, GOT 0x65554), requestSIM_
   OpenChannelWithSw (0x3fb2c), usim_fcp_query_tag.
4. Runtime experiments: gsm.sim.ril.testsim=1 + rild restarts —
   no IMSI unlock. AT+CIMI remains functional at the MD level.
5. The phone's SD slot CANNOT substitute a SIM reader (SD is
   not an ISO-7816 smartcard; AID/IMSI live only on the SIM).

## The single remaining unknown = 16 bytes of AID
Sources: (a) PC SIM reader (~$5, reads AID+IMSI in minutes);
(b) stock MD on another NVD state (the slog we paused);
(c) operator's USIM app spec — IR-MCI (Hamrah-e Aval) cards
typically carry AID A0000000871002Fxxxxxxx but byte-exactness
is required, so guessing is NOT viable.

## State
- Phone: r97 READY. gsm.sim.ril.testsim=1 set (harmless, can
  reset with setprop 0).
- Artifacts: mril.so disasm on server (/tmp/mril-full.asm),
  analyses in this report.
