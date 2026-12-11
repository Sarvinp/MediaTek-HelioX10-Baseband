# Round 68 — UMTS MIPI Event Port + Hot-Swap OFF Built: r68.img ready (modem-ver-68)

## User's 4 SIM checks — verdicts (evidence-based)
1. **Hot-plug GPIO polarity/debounce**: config IS wrong — build had
   `SIM_HOT_SWAP = SIM_SLOT_2` (slot 2!) on a single-SIM slot-1 phone.
   Observed failure mode doesn't match spurious-removal (our logs show
   MISSING +EIND:2, not spurious), but wrong-slot EINT = legit hazard.
   → rider applied: SIM_HOT_SWAP = NONE (exactly the user's #4 bypass
   suggestion, source-level).
2. **VSIM voltage class**: EXCLUDED empirically — full T=1 USIM sessions,
   UST/keys reads, session OPEN all succeeded (R40/R65). Voltage/clock
   negotiation kills APDUs at ATR; ours ran long sessions at speed.
3. **SIM clock/ETU/parity timeout**: EXCLUDED — same evidence.
4. **HTC proprietary bypass**: confirmed direction — stock likely doesn't
   wire the handler; our build compiled it in for the wrong slot.

## Build contents (r68)
- Source port: UMTS RX event tables B1,B2,B3,B4,B5,B8 ← stock SEQ_C
  6-event canonical sequence (ASM/PA/ANT ON+OFF, idx 0-12)
  — verified in payload @0x83db9c, 6 copies (was 1 skeleton event)
- SIM_HOT_SWAP = NONE (LWG EXT.mak, backup /tmp/lwg_mak.r68bak)
- Full mk48 no-asserts patch set: 18 ephy checker nops + 2 mml1 + 6
  wrevent + fix2 FE01 gate (all symbol-resolved on the fresh ELF)
- ul1d_custom_mipi.c backup: .r67bak on server

## Build-system notes (for next time)
- Build = `PERL_USE_UNSAFE_INC=1 perl make.pl 'LCSH6795_LWT_L(LWG).mak' new`
  from tree root (without the env var emigen fails: perl 5.34 @INC)
- A failed `make -C make` attempt wiped build/ state (809k lines) —
  restored via `git checkout -- build/`
- modem_1_lwg_n.img in bin/ is STALE (packaging separate) — always pack
  via mk_r68.py-style pipeline; r68.img = 64B stock header + patched
  MDBIN, 8992888 bytes, sha 99d117e637c639fc

## Status
- r68.img pulled to PC: D:/htc-modem/modem-ver-68/modem_1_lwg_n.img.r68-mipi-events-hotsim-none.img
- DIAGNOSTIC build (TX events + CW DATA tables still skeleton) — expect
  either assert gone, assert moved (data-index), or SIM behavior change
  from hot-swap OFF
- Phone still on r52b + original rild; FLASH NEEDS USER GO-AHEAD
