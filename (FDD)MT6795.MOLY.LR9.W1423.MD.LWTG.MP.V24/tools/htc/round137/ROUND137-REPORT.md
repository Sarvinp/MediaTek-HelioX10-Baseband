# Round 137 — Stock+EPHY-NOP: New Data Abort @0x1eba37 — NOP Was Too Blunt (modem-ver-137)

## What happened
- Stock image with 15 EPHY-check heads nop'd (bx lr) flashed.
- New data abort @0x1eba37 — that address is INSIDE one of the
  very functions we nop'd (the 0x1ecXXX EPHY region, +0xd72 past
  the first patched site). The bx lr heads broke a CALLING
  CONTRACT: callers pass in with specific stack/regs and read
  results from memory written by the function's body. bx lr on
  entry skips the epilogue-independent contract — callers then
  read uninitialized/garbage "results" and deref them.
- (r68d worked in custom because there we nopped the CALLS or
  full bodies with register-state care, and the custom build's
  callers tolerated missing results.)

## Lesson
In the stock binary, EPHY check functions must be neutered the
same careful way r68d did for custom: NOP THE BL CALL SITES (find
callers via BL scan), not the function heads.

## Route 1 status: needs precise caller-nopping (doable — the
## disasm + BL-scan pipeline exists; next session item 1)

## State
- Phone: rolled back to r97 (booting), will be READY.
- stock_ephy_patched.img preserved for the caller-nop fix.
