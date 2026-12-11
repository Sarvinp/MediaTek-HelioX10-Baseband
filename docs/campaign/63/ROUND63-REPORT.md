# Round 63 — Injection Route Dead (Re-entrancy); Stable Base Restored (modem-ver-63)

## Tests
- r63: malformed patch (20B into 16B window — python slice extended the
  array; payload +4 bytes, layout shifted). Booted but SIM dead. MY BUG,
  caught by the length check before boot; documented.
- r63b: corrected exact-16B injection, phase=3, BL verified: SAME crash
  (fatal 2080/2) => calling sim_get_ps_info from the usim tail is
  structurally unsafe (re-entrancy in the SIM task), regardless of args.
  ROUTE F CLOSED.

## Route status
- A (mirror stock's USIM IMSI read): stock libsim is a different build;
  prologue/string anchors don't match; 0x6f07 literal hunt = 28 scattered
  data hits, no tractable target. PARKED.
- B (ILM trigger): legacy path is a call chain, not ILM-driven; no such
  message exists to send. CLOSED (as originally conceived).
- F (inline injection): crashes. CLOSED.
- C (rild-side GET_IMSI): OPEN — the last route. Handler sends AT+CIMI
  (string @0x4c5ae in mtk-ril.so); needs finding the caller and serving
  the response from a source we control (the real IMSI must come from the
  card — readable only via the framework's own SIM_IO, which the RIL
  itself performs; a rild patch could chain: on GET_IMSI, issue internal
  SIM_IO read of 6F07, parse, respond).

## Stable base
- r61l + rild v4: READY stable (restored & confirmed again).

## ver-64 = Route C execution: disasm around AT+CIMI string xref in
mtk-ril.so; plan the internal-SIM_IO chain or an equivalent.
