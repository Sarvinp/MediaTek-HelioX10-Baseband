# Round 161 — Custom-build assert chain peeled to the last gate
# (modem-ver-161)

## Sequence this round (b6..b9, one change per flash, verified)
| build | change | result (T+11.5) |
|-------|--------|-----------------|
| b6 | nop mml1:387 emitter (476d38-43, 12B: ldr+movw+ldr+blx) | 387 GONE → ephy:135 |
| b7 | nop ephy135 caller bl @1eb464 | ephy family GONE → wrevent:529 |
| b8 | nop 529 blx @68fa6c/6a0504 | 529 STILL fires, no crash |
| b9 | b8 + force-USIM @4e4eea (r159 patch, byte-identical site) | 529 STILL fires, no crash |

## Errors owned
- b5: nop'd movw at +2 offset (476d3c instead of 476d3a) →
  half-instruction jump → data abort. Fixed in b6 with
  byte-asserts on every site before write.
- b9 build script: wrong halfword pairing twice, caught by
  asserts (never flashed); third attempt asserted each half
  separately and flashed correctly.
- 6903da/6a0eaa "529 sites" were a memory error — those
  addresses hold data writes (strb), not branches; the real
  movw#529+blx sites are 68fa66/6a04fe (now nop'd in b8).

## Current understanding of wrevent:529
- Not the 0x68/0x6a movw-blx emitters (b8 disproved).
- Not dependent on SIM path mode (b9 disproved force-USIM
  dependency).
- Matches r97-era knowledge: line# 529 arrives RUNTIME from
  the DSP event walk; the DSP walk needs real tables — the
  BandNone:=Band1 change IS in these builds but the walk is
  still failing → the table shape/content is still not what
  the DSP FMC expects (r51: 'assert args all zero = NULL-table
  sanity check').

## Phone state
b9 on board: stable boot, only wrevent:529 8-9s loop, SIM
NOT_READY, no crashes. Rollback: r97_forceusim.img (fully
clean boot, round 159).

## Next: attack 529 at the DSP-table level
1. Disasm the DSP FMC walk expectations: find what table
   'eventTable_p->mipi_data_s...' walk requires (r51 option B,
   now with working symbols from libul1_hs_plus.a exports).
2. Alternative quick probe: ccci debug=1 trick from r51 —
   'HALTS the DSP dump thread: 23min clean, registered, but
   NO RSSI' — if 529 stops under debug=1, confirms DSP-walk
   origin in THIS build and gives a registered phone (bars
   possible via SIGQ?) while we fix tables properly.
