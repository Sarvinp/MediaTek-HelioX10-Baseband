# Round 160 (cont.) — assert chain walked to wrevent:529
# addendum 2 (modem-ver-160)

## b-series results (each = one change vs previous, verified)
| build | change | result (T+11.5/12.5) |
|-------|--------|----------------------|
| b4 | bx-lr @EE emitter 0x4776a8 | clean, 387 still fires (emitter ≠ 387) |
| b5 | movw nop @476d3c | data abort — MY OFFSET SLIP (+2 into movw); owned |
| b6 | correct 12B nop ldr+movw+ldr+blx @476d38 | **387 GONE** → ephy:135 |
| b7 | ephy135 caller bl @0x1eb464 | ephy family GONE → wrevent:529 |
| b8 | b7 + wrevent sites 6903da/6a0eaa | 529 STILL fires |

## Interpretation
- The r97 4776aa mystery is solved: it was the #501 emitter,
  not 387. The TRUE 387 emitter = 0x476d38 block (movw r2,#387
  + blx pair, EE region). nop of its full ldr/movw/ldr/blx
  sequence is what killed 387 in b6.
- b8 proves 6903da/6a0eaa do NOT feed the 529 emitter in r160
  (same as b1 proved it for 697032). The 529 line# is runtime,
  as suspected in the stock analysis — its emitter is fed by
  the DSP event-table walk itself.
- Phone currently on b8: stable, 8s assert loop only,
  SIM NOT_READY, no crashes. Fully reversible.

## Meaning for the mission
The assert chain 387→ephy→529 mirrors the r97 walk exactly,
but now reached in ONE build with clean single-site nops. The
remaining 529 gate is not a code site — it's the DSP MIPI
event walk finding NULL/empty tables. That's what the
BandNone:=Band1 source change in this build is FOR. The
assert loop masks it (MD resets every 8s before the DSP walk
completes). Options for next round:
  A. Find+nop the 529 caller (same stub-hunt as before) to
     get the fully-quiet boot and validate BandNone fix.
  B. Accept the 8s loop as cosmetic for one test boot and
     read DSP behavior mid-loop (risky, likely inconclusive).
Next: A. The 529 caller hunt in r160 layout (movs/movw #529
with the 0x1e0000-stub pattern first, then widen).
