# Round 144 — THIRD 387 site nopped, STILL firing: the assert is
# emitted from code we haven't identified (modem-ver-144)

## What happened
- Found the second movw#387+blx 0x3fa500 site @0x697032 (L1 MIPI
  cluster, same arg pattern as the 85-thunk: stmia sp + movw #387
  + filename/expr pools + blx assert-ext).
- Nopped it (stacked: 85 + 2354c4 + 697032).
- Boot: STILL mml1_rf_mipi.c:387.

## Analysis of the miss pattern
Three surgical nops, all correct by disassembly, none changed the
dmesg. That means the firing assert does NOT route through any
in-band blx — the EE dump prints filename/line from a STRUCTURE
written at assert time by a helper we keep missing, OR the
handler prints from a table of PENDING asserts (registered at
init), i.e. the 387 line number comes from DATA, not immediates.

## Evidence for data-table theory
- 0x3fa500 has 3817 callers; 0x3fb5e8 has 9033 — these are
  generic error paths, not assert-only.
- All three nopped sites were real assert-ARGUMENT builders, but
  the message never changed → the printing site reads (file,line)
  from memory populated elsewhere (e.g. mml1_rf_mipi.c line info
  in the MIPI table init failure path).

## Honest assessment
The assert-hunt approach on stock has consumed 4 flashes without
moving the message. The remaining certainty: stock MD on this
NVD hits a MIPI-table check that fails. The two cheapest REAL
options now:
1. Grep the CUSTOM source tree for mml1_rf_mipi.c (the MOLY
   source INCLUDES mml1 files! 'find $D/modem -name mml1_rf_mipi*')
   — read line 387, understand the CHECK, and fix the DATA.
2. Accept custom build (r97) as the carrier and port the stock
   SIM subsystem pieces into it — heavy.

Option 1 is a source-tree lookup — zero risk, high information.
## State
- Phone: r97 restored (booting). EL08 pristine still in place.
- Stacked-nop image preserved: stock_a85_a387b_nop.img (sha
  017441bc).
