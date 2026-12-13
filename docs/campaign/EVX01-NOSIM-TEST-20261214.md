# No-SIM empty-tray boot test — result (2026-12-13, Hermes)

**Setup:** live r15 (md5 `b7c813b3…`), SIM tray physically removed before boot.
Modem booted normally, SIM state `ABSENT` at boot (the driver correctly detects no
card). Capture armed (mode=2 SD), full reboot, ~8-minute mdlog loop, then pull.

**Result: the trace is SILENT — zero `[EXC]` storms.**

| capture | `[EXC]` storm lines | fatal 521 | notes |
|---|---|---|---|
| with card (r15, earlier today) | 2,497 | 1 | the known fault loop |
| **no card, session 1** | **0** | **0** | `[L1usim_Reset] retry/retry_2` loop only |
| **no card, session 2** | **0** | **0** | same clean retry loop |

With the tray out, the SIM driver enters its normal ATR-retry cycle
(`[L1usim_Reset,3799] retry 0/1`, `[L1usim_Reset,3823] retry_2 0/1`) and sits there
stably. No RX corruption, no stack fault (fresh EE dump: KSATSIM allocated 4,800,
`saved_error_reason = 0` — no error recorded), no fatal.

Two session folders carried an `EE_ASSERT` suffix; the saved error fields in the
associated dump are zeroed (`reason 0`, "PC" lands in EXTSRAM data) — a benign/low
grade EE record, not the SIM fatal. Noted; no action.

## Interpretation

1. **The null-byte flood is card-traffic-dependent.** The modem does not corrupt
   itself in the absence of card exchanges: no ATR → no RX → no storms → no stack
   descent → no 521. The free-running-noise hypothesis is dead.
2. The trigger is specifically the **ATR/APDU exchange path** — consistent with both
   remaining root candidates:
   - (A) the rebuild's SIM-controller clock/mode corrupts the data the card sends
     during exchanges, or
   - (B) this specific card's exchange pattern triggers it.
3. The empty-tray test cannot split (A) vs (B) — with no card there is no traffic at
   all. The splitter is the **ATR-only card test**: a dead/old/different-carrier SIM
   that merely answers ATR. Storms on ATR alone → the modem corrupts whatever
   arrives (clock root near-certain, card-independent). Clean init on a different
   card → card quirk confirmed.

## State

Phone: r15 live, Enforcing, engines stopped, tray out, SIM `NOT_READY`.
Artifacts: `r15-nosim-capture/` (two muxraws 6.2/5.9 MB + texts + 94 MB EE dump).
No subscriber identifiers accessed (no card present).
