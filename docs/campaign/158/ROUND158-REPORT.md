# Round 158 — All six 387-candidate sites nopped; assert STILL
# fires: the 387 source is not any movw#387 site (modem-ver-158)

## Complete site list (definitive scan, correct encoding)
Correct movw #387 encoding (i=0, imm3=1, imm8=0x83): exactly 16
sites in the whole image. All 16 checked for following BL:
6 callers identified. Nops now stacked (6 sites total):
  0x1eba72 (ephy:85 emitter call)      ✓ proven
  0x2354c4 (movw#387 + bl 0x3fb5e8)    ✓
  0x697032 (movw#387 + blx 0x3fa500)   ✓
  0x1eb8fc / 0x1eb920 / 0x1eb94c       ✓ (mipi_table_config_
    assert_check's three range-check emitters, via named fn
    from custom ELF symbols)
Boot with all six: **mml1_rf_mipi.c:387 STILL fires every 8s.**

## What this proves
The firing assert's line=387 does NOT come from any static
movw-immediate in the loaded image. The (file,line) pair is
produced at runtime — most plausibly:
  - the assert record carries a CHECK-ID / struct pointer and
    the EE formatter resolves (file,line) from a TABLE (which
    also explains the single-ref 0x72ef83 filename and the
    failed imm-hunts), and the table's 387 entry fires from a
    check whose code contains NO 387 constant.
⇒ Site-hunting by immediate value is EXHAUSTED (proven
  exhaustively: all 16 sites enumerated, all plausible callers
  nopped). 

## The remaining technical route
Find the runtime TABLE: the EE formatter reads (file,line)
from the assert record. The record writer = the single common
assert funnel (the 'Invalid parameter: file = %s, line = %d'
formatter family at 0x6c5bxx strings). Back-trace: find code
referencing the 'file = %s' format string (via ADR — no pool
refs, so scan ADD-instruction pairs), then find what fills
its args — that reveals the record layout, then locate the
LIVE record (RAM address range) and the table it reads.
Cost: another deep session, no guaranteed landing.

## Strategic state (unchanged costs)
- Stock+nops: boots to a stable mipi:387 assert-loop (md
  crashes/respawns) — still no SIM.
- r97: stable, ready, SIM IO for normal EFs works live.
- Card AID: A0000000871002 (proven).
## Rollback
- r97 restored immediately after T+8 sample.
