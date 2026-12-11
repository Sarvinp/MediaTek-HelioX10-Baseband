# Round 140 — Assert-site hunt: the filename literal is NOT the
# assert's argument (modem-ver-140)

## Findings
- "ephy_rf_error_check.c" appears EXACTLY ONCE in the stock image
  (file off 0x6fd00c, vaddr 0x6fcecc with vaddr=fileoff-0x140
  mapping CONFIRMED via the r137 abort-PC anchor).
- The single u32 literal referencing it (at 0x1ea4a0) is used as a
  u16 ARRAY BASE, not as an assert argument — the ASCII text is
  coincidental table content, NOT the filename string.
- Conclusion: the assert's filename is supplied through the MD
  exception/debug metadata path (not a plain .text literal), so
  the (file,line) argument-pair hunt in the main image cannot
  find the assert call site this way.

## Custom-source cross-check
- The tree's ephy_rf_custom_error_check.c line ~85 region is
  includes/defines — line numbers don't correspond (different
  file anyway: stock's own ephy_rf_error_check.c is not in tree).

## Honest state
Assert-site hunt needs a different identifier: the line=85 VALUE
must still be passed somewhere (register immediate). Next probes:
  (a) disassemble around the two functions that reference the
      0x6fcXXX literal cluster (0x1ea380-0x1ea5c0 region) looking
      for 'movs rX,#85' / movw #85 followed by a bl to the known
      MTK assert-export (kal_assert_fail / ext_assert from the
      CUSTOM binary's import list — find its stock sibling by
      signature),
  (b) OR bypass entirely: flash stock with r68d's proven trick —
      the custom binary nopped EPHY assert CALLS by address; the
      same call sites exist in stock (same compiler revision)
      — r68d's patched addresses minus our known deltas could
      transfer directly.

## State
- Phone: r97 READY (untouched this round — pure analysis).
