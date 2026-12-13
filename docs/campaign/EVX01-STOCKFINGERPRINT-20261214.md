# Stock-fingerprint capture — the decisive comparison (2026-12-14, Hermes)

**Procedure:** flash #13 = pristine stock modem (`modem_1_lwg_n-from-phone-stock.img`,
md5 `60ec997c…`, 9,248,164 B — pushed and byte-verified, flashed, size re-read on
device). The live DB is already stock (`5353d505…`), so the pairing law held and the
device ran its ORIGINAL stock configuration. Capture armed, full reboot, ~8-minute
mdlog loop, pull. Then flash #14 = r15 restore (`b7c813b3…`, site `0x6D04D1 = 0x12`
verified pre/post), reboot, `md1:4/3/3`, `NOT_READY`, Enforcing.

## The matrix — everything measured tonight

| # | build | card | `[EXC]` storms | fatal 521 | SIM state |
|---|---|---|---|---|---|
| 1 | EVX01 r15 | card #1 (TA1 0x96, SPEED_16) | 2,497 | 1 | NOT_READY |
| 2 | EVX01 r15 | card #2 (TA1 0x95, SPEED_32) | 2,216 | 1 | NOT_READY |
| 3 | EVX01 r15 | **no card** | **0** | **0** | clean ATR-retry loop |
| 4 | **STOCK** | **card #1 — the SAME card as row 1** | **0** | **0** | **READY, registered IR-MCI** |
| 5 | EVX01 r15 (restored) | card #1 | — (research state) | — | NOT_READY (confirmed post-restore) |

Stock trace reference line: `[SIM_DRV]: L1usim_Reset OK voltage: 4, T: 0, app: 1,
speed:3` (card #1, TA1 0x96 — the user had re-inserted the primary card for the
stock run; ATR `3B9F96…` confirmed in the capture), then the complete init flow to
READY and network registration.

## Conclusions

1. **The card axis is closed:** two different cards flood identically on EVX01; the
   ORIGINAL card runs perfectly on stock — READY and registered.
2. **The digital clock-gate layer is closed:** the stock-vs-EVX01 static diff of
   all 13 clock functions (including the complete factory ISO7816 test) is
   constant-for-constant identical (see `EVX01-CLKDIFF-20261214.md`).
3. **The divergence is real, modem-side, exchange-triggered, and lives where the
   static diff cannot see:** the running clock source (mux/PLL behind
   `DRV_ICC_CLKSRC_Lock`'s reference-counting wrapper), the analog domain of that
   source, or a subsystem absent from the GPL drop (DHL/serialization) or on the
   DSP side.

## Next options (in order of cost)

1. **Runtime source-clock capture:** instrument or probe the source-mux registers
   at fault time on both builds (a small print-side patch on the existing
   `L1usim_Reset OK` path, or a hardware scope on the SIM CLK line — the only
   method that sees the analog truth directly).
2. **Transplant route:** replace the EVX01 SIM-driver binary block(s) with stock's
   — inherit stock's exact runtime behavior wholesale; the transplant-class edit is
   proven in this campaign.
3. **Locate the absent GPL sources** (DHL serialization) and rebuild closer to the
   shipped binary.

Phone: r15 live (flash #14 verified), Enforcing, engines stopped, SIM `NOT_READY`.
Artifacts: `stock_card2.muxraw` (64,147,508 B — stock running mode) + text;
`nosim_s1/s2`, `card2` captures. No subscriber identifiers recorded (the operator
name and registration state only).
