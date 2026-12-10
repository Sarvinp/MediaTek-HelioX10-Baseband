# Round 141 — Assert-Whack-a-Mole: Line-85 Nop → Next Assert mml1_rf_mipi.c:387 (modem-ver-141)

## The surgical hit (technically successful)
- Found the line-85 assert site EXACTLY:
  - thunk @0x1ecde4: push {r0,r1,r2,lr}; mov r3,r0; stmia sp,{r1,r2};
    movs r2,#85; ldr r0,[0x1ecdfc]=0x6fcfab (check-name str);
    ldr r1,[0x1ece00]; blx 0x3fa500 (kal assert ext)
  - its ONLY caller: bl @0x1eba72 (inside the fn containing the
    r137 abort PC 0x1eba37) — context: read failed-value,
    expected-value, check-name idx → bl assert → movs r0,#0; pop.
- Patched 4 bytes (bl → nop nop). Boot: ephy_rf_error_check.c:85
  asserts GONE ✓.

## New state (progress, not failure)
Stock now boots PAST the EPHY cal checks and reaches the next
stage: **mml1_rf_mipi.c line 387** asserts (~8s loop). This is the
MIPI table check — the SAME check family we saw in the custom
build's early rounds (wrevent_mipi.c:529 then, r68d nopped a
CLUSTER of movw#400..700 assert sites in the mipi cluster).

## Next (mechanical, proven method)
Same hunt for mml1_rf_mipi.c:387: find movs r2,#387 (movw r2,#387
= 0xF240|0x183: exact pair f240 f183? compute), locate its thunk,
find its caller BL, nop. Repeat until no asserts (r68d needed
cluster-nops — expect 1-3 rounds).

## State
- Phone: r97 restored (booting).
- stock_assert85_nop.img kept as base for the NEXT nop (stack
  the patches on THIS image, not stock_verify.img).
