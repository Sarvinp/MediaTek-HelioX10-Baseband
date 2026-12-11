# Round 159 — Stock EE-record back-trace + Route B revive
# (modem-ver-159)

## Part 1: Stock assert-hunt (continued from R158)
Traced the stock EE formatter's filename pool (full-path
strings 'modem/ul1/.../*.c' @0x72eexx region, referenced via
pool+(-0x40) from assert-report fn @0x477xxx; its blx veneers
0x3faad0/0x3fb6d4 → RAM 0x7003xxxx = EE code NOT in the image
file — runtime-region only).

Sequence of gates defeated this round (each verified on
device, one change per flash):
| gate | site | result |
|------|------|--------|
| mipi:387 emitters (from r158) | 4776aa/b0 (+ all 16 movw#387 sites ruled out) | NEXT FILE |
| ephy_rf_error_check.c:135 | bl 0x1ebdd4 (caller of stub 0x1ecee0) | NEXT LINE |
| ephy:92 | bl 0x1ebd12 (stub 0x1ece06 movs r2,#92) | NEXT LINE |
| ephy:99 | bl 0x1ebd4a (stub 0x1ece24 movs r2,#99) | NEXT LINE |
| ephy:129 | bl 0x1ec0e6 (stub 0x1ecec0 movs r2,#129) | EPHY DONE |
| wrevent_mipi.c:529 | 17 movw#529 sites + 184-branch cluster nop (r68d-style) | STILL FIRES |

Hard lessons:
- 0x30610 'movw #529' was mid-instruction; nop'ing it or its
  following word → UL1 UNDEFINE fault 198309 (0x30605).
  Reverted immediately; cluster nop does NOT include it.
- wrevent:529 line number is RUNTIME (like 387) — no static
  emitter exists; the 0x69xxxx 400..700 movw sites are other
  functions' line numbers, not this assert.
- Final stock image shipped: stock_full529b (13 nop sites,
  sha ea7e246ce32652ed) — ephy family fully silenced.

## Part 2: Route B revive (custom build) — REAL PROGRESS
Pulled libsim.a + libl4.a from mtk_rel on the build server:
- sim_read_imsi_req_handler (sim_handler.obj) fully disassembled.
- Found the SAME function in both stock image @0x4e57da and
  custom r97 @0x4e4e6a — code identical except link offsets
  (diff = 17 bytes, all bl/literal resolves). The custom build
  did NOT regress here.
- Handler flow: [r4+0x46] (card mode): 1 → legacy-record path;
  2 → USIM path (usim_select_aid → usim_select → read_binary);
  else → fail tail (result!=1 → l4c sends 0xFF-filled IMSI →
  AP GENERIC_FAILURE).
- l4c_sim_read_imsi_cnf_hdlr confirmed: [r0+14]==0 → error;
  only [r0+4]==1 emits nibbles; else CCCI 0x107 carries FFs.

### Patch: force-USIM-path (r97_forceusim.img, sha 8660b4e1)
@0x4e4eea: 'cmp r7,#2; bne fail' → 'movs r7,#2; nop'
(first attempt @4e4ee7 hit cmp r7,#1's straddle — caught in
hex review BEFORE flashing, corrected offset, no bad flash).

### Device result (T+7.5)
- Custom build BOOTS CLEAN — no assert loop (first custom
  boot in ~50 rounds without data-abort/assert reset!).
- NEW single assert appears: RFD_MIPIevent.c @FMC line 134.
- ROUND-51 KNOWLEDGE RECOVERED: RFD_MIPIevent is DSP-side
  (not in ARM tree) — the DSP MIPI event walk never completes
  in our images; assert + missing RSSI are ONE bug. Stock
  r50 registered home 5-12min WITH tables; MOLY-generic
  UMTS/LTE tables = the DSP gets NULL/empty event tables.
- SIM still NOT_READY: IMSI path fix alone insufficient —
  DSP RF event walk must complete for full SIM+RF bring-up.

## Next steps
1. Port stock UMTS DATA tables (r51 knew addresses in STOCK:
   B1@0x892a88 B2@0x892f50 B5@0x893418 B8@0x893a00,
   TX @0x891f64/0x893fb4/0x894eac) into the custom build's
   shared-mem init — DSP walk then completes (r51 option C).
2. Keep force-usim patch (no regression, correct path forced).
3. Re-test CIMI after DSP fix — expect IMSI read + RSSI.

## Artifacts
- modem-ver-159/: this report; r97_forceusim.img on PC;
  stock_full529b.img (final stock nop stack).
- Server commit: see git log round-159.
