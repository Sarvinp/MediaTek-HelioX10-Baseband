# Round 162 — NVRAM defaults restored; chain at the DSP wall
# (modem-ver-162, continuing r161 b-series)

## Major progress this round
1. **NVRAM root cause found**: 39 all-zero + 24 header-only
   CALIBRAT records (EL5Q/R/S/T = MIPI TX data per-band,
   EL54-5F, EL6I/J, UL13-1A, ULB0/1...) shadow the MD's
   compiled-in MOLY-generic defaults. These zero files were
   the NULL tables behind the whole assert chain.
2. **Fix applied**: deleted the 63 dead records (all 321
   backed up to PC first). MD regenerated them from
   NVRAM_DEFAULT_FUNC at boot (EL5Q family recreated ✓).
   Chain restarted at ephy:105 (new line — the default data
   now flows through checks that never ran before).
3. **b12→b13**: mapped ALL remaining ephy stubs + callers in
   one pass (1ec4f4/1eb056=111, 1ec514/1eb730, 1ec536/1eb972
   =123, 1ec590/1eaf8c+1eafb0=147) and nop'd them together.
   **ephy family fully silenced again** (with default tables).
4. b14 (wrevent dispatcher @21eae8 → bx lr): no effect → the
   529 record comes from the DSP directly.
5. b15 discovered b13 ALREADY had 4776a8 bx-lr (patch stack
   bookkeeping) — b15 == b13. Confirmed 529 unchanged.

## Understanding (now evidence-backed)
- CCCI dump shows the assert record {wrevent_mipi.c, 529,
  para0-2 all zero} arrives as a FORMATTED record from the
  DSP side (r51: RFD_MIPIevent is DSP-side, ARM can't patch
  it). The ARM EE just prints it (printer = RAM-only code).
- With default tables restored, the DSP STILL fails the FMC
  walk: defaults lack device-specific RF cal (HTC's factory
  data was lost pre-project; raw nvram partition holds only
  ~6.5KB of it).

## Phone state
b13 (= b15) on board: stable boot, only wrevent:529 loop,
SIM NOT_READY, no crashes. Rollbacks: r97_forceusim (clean),
r161_stable (pre-NVRAM state).

## Honest assessment + remaining options
The DSP walk failure needs device-specific cal data that no
longer exists on this phone. Without it, MD will keep hitting
the FMC check whenever the DSP runs the MIPI event walk —
i.e., whenever RF tries to come up. Options:
A. Accept the 9s assert loop but let registration proceed
   between resets (r50 evidence: registered 5-12min windows
   WITH this assert active). Watch gsm.operator.alpha for
   registration + try AT+CRSM for IMSI between resets.
B. Feed the DSP synthetic-but-plausible cal (fabricate MIPI
   TX defaults from the Band1 tables we already ported) —
   write them into the regenerated EL5Q family records.
   Device writes to NVRAM = needs explicit OK per policy.
C. Debug=1 DSP-halt probe (r51: registered 23min, no RSSI).

Recommendation: A first (zero risk, already running — just
monitor), then B with your OK (NVRAM writes), C as fallback.
