# Round 168 — the :105 hunt: 7 controlled experiments, one wall (modem-ver-165)

## Setup (all flashes tonight used the GOOD regenerated cal on phone)

| # | Build | Change | Result |
|---|-------|--------|--------|
| 1 | r162_nousim (source) | baseline custom | :105 loop |
| 2 | fresh source (custom/ = r161 HEAD) | revert later edits | :105 loop |
| 3 | build 2 + 72 stock value-pairs transplanted into UMTS tables | data fix | :105 loop |
| 4 | exp/ephy-mipi-check-nop branch | all-20-EPHY-nop SOURCE branch | :105 loop |
| 5 | build 4 + r51e UMTS full port | more stock tables | :105 loop |
| 6 | nousim + all-12-reporter-stubs nop | swallow asserts | data abort 0x37f151 (Kal task) |
| 7 | r162_b1 (old binary nop stack) | same as before | :105 + rild stops |

Also: r167_silent (EE-reporter gate patched to always-swallow) - :105 EE
still raised (the record goes through a different raise path than the
reporter function we patched).

## What was learned
- The ephy:105 EE record fires REGARDLESS of: UMTS table values
  (byte-identical to stock), branch, build date, assert-swallowing.
- Bypassing the checks (stub nops) crashes Kal task creation at
  0x37f151 ('task != self') - the checks are load-bearing.
- The check function family lives at 0x1ec334-0x1ec470 + stub array
  0x1ec474-0x1ec631 (0x20-byte stubs, one per check line).
- The EE reporter (RAM 0x70023fc0) gates on UL1D_HSPA_SEC_Trace_Filter
  (RAM 0x70041009, INTSRAM_RW, libul1_hs_plus UL1D_HSPA_Trace1.obj) -
  patching ITS gate did not stop the EE: the record is raised by the
  DSP-side path (CCCI EX), not this ARM logger.
- Stock NEVER fires :105 with the same NVRAM cal -> the failing input
  is compiled into the custom image at a layer below the tables we
  transplanted (candidates: GGE/2G MIPI tables (never ported), LTE
  BandNone rows, DSP-fed smem init, or the check's expected constants).

## Conclusion
Bars-on-custom requires the ephy:105 check input chain to be traced to
its source (EPHY_RF_Check family, ~days of RE) or the DSP blob to be
defeated (possibly infeasible). 7 experiments tonight each eliminated
one hypothesis; phone restored to working stock state after each.

## Phone state
STOCK modem + regenerated cal = IR-MCI registered, signal 17-18, SIM
READY, 0 asserts. Revert procedure proven (2 min, tested 3x tonight).

## All builds preserved in modem-ver-165/
nousim_ephyall(2)/ret0/r167_fresh/values6/silent + stock + golden cal.
