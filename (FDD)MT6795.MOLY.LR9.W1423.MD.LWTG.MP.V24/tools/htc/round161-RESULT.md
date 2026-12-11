# Round 161 — TTF measurement: BandNone:=Band1 WORKS
# (modem-ver-161)

## Clean-boot measurement (b9, debug=0, fresh reboot)
- First wrevent:529 at **T+214s** (was T+8s in the pre-fix era)
- Cadence after: ~120-130s between hits (214→381→510→630→751)
- 3-4 hits per 8min window, stable, no crashes, no resets

## Interpretation
The BandNone:=Band1 rows DID change what the DSP finds: the
MIPI event walk now gets REAL rows and runs ~25x longer
before dying. The stretch proves the r51 diagnosis: the DSP
walk dies on MISSING/EMPTY tables — we fixed the event rows,
but the walk still needs the DATA tables (RX/TX data + TPC +
ASM isolation — still NULL in wcustomdata.c) to complete.

The remaining walk = deeper table types. wcustomdata.c
currently passes NULL for: UMTS_MIPI_INITIAL_CW,
SLEEP_CW, RX_DATA, TX_DATA, TPC, ASM_ISOLATION (all NULL
today, only EVENT rows got the Band1 copy).

## Next round plan
1. In ul1d_custom_mipi.c, copy Band1's RX_DATA/TX_DATA/
   TPC/ASM rows over BandNone equivalents (same edit shape
   as the event tables — source-level, rebuild).
2. Rebuild, repackage, measure TTF again. Expect: TTF →
   very long or zero asserts; then SIM/CIMI check.
3. If SIM comes READY: immediately test AT+CIMI (the
   force-USIM patch is in this build).

## Phone state
b9, stable, 529 loop at ~2min cadence, SIM NOT_READY,
fully reversible (r97 + force-usim is the fallback).
