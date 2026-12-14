# ROUND15-B — RF Failure Evidence Review (2026-12-14)

## The three questions, separated

**Q1. What directly caused the #17 assertion?**
**Established (the execution-moment evidence):** the Band-1 RX event was activated
(the executor selector = 1, the walk frame), the walk selected range 2..5, the rows
2–3 carry type 2, rows 4–5 are zero; the walk stopped at the zero-type record 4 and
asserted at `ephy_rf_error_check.c:85` (`Data_Seq_Type`, args 0/1/0), with the saved
r5 pointing at the record-4 type field. The config (EL31_000/EL52_001 RAM copies) is
bit-identical to the r15 run's.

**Q2. Is the stored calibration pair invalid for this hardware variant?**
**Established (the stored-data level):** EL52_001 records 4–5 are zero on disk while
the event entry demands 2..5 — the pair is internally inconsistent **as stored**.
**Not established:** whether this constitutes a factory-calibration defect or the
expected template shape — a healthy same-variant reference pair is required and does
not exist in the accessible artifacts.

**Q3. Why do the boot outcomes differ between r15 and #17?**
**Established:** only the #17 run shows the walk-frame evidence (the saved r5) and the
pre-SIM crash; the r15 run booted to the SIM phase. The assert-path code logic is
identical across all four builds (the aligned mnemonics). The differing input is the
**runtime activation/walk**, whose origin (the upstream caller gate above
`mipi_dram_data_composite`) is unresolved.

## Evidence-type comparison table

| item | r15 | v3 | v3b | v4 (#17) |
|---|---|---|---|---|
| SetCustomData write target (the code literal) | measured: 0xF31A10E4 | measured: 0xF31A1264 | measured: 0xF31A1264 | measured: 0xF31A1264 |
| rfDramStartAddr/mode-0 table literal | measured: 0xF31C6C00 / 0xF31DFFEC | measured: 0xF31C6D80 / 0xF31E016C | measured (as v3b) | measured (as v3b) |
| the registration values (the snapshot) | measured: 0x00EA0200 ×2 at 0xF31A10E4/0xF31C6C00 | **unavailable** (no v3 dump) | **unavailable** (the partials only) | measured: 0x00EA0200 ×2 at 0xF31A1264/0xF31C6D80 |
| the mode-0 table state (the snapshot) | measured: populated @0xF31DFFEC | **unavailable** | **unavailable** | measured: populated @0xF31E016C |
| the walk execution (the frame) | unconfirmed (no frame) | unavailable | unavailable | measured: the r5 → the rec4 type field |
| the assert occurrence | none (booted to SIM) | none observed (no dump/trace of the v3 runtime) | the crash loop (the pre-SIM) | the assert + the pre-SIM crash loop |
| the DNL execution (the trace) | the r16d_a = 310 DNL lines (the TX stage) | unavailable | 0 (the #16 partials) | 0 (the #17 partials) |

Witness-type legend: measured = read from the artifact at a verified address;
reported = the second AI's frame analysis (the accepted, partially reproduced);
inferred = the chain-of-custody reasoning; unavailable = no artifact.

## What would resolve each remaining question

- **Q2:** a healthy same-variant EL31_000/EL52_001 pair (the device + the hashes) —
  compares the record 4/5 contents and the event range against a known-good pair.
- **Q3:** an execution-moment witness at the walk-chain entry for a non-#17 build —
  either a full EE dump captured during an RX-active window on the v3 or r15 build
  (the ROM identity registered first), or the chain-entry instrumentation (a flash,
  requiring separate approval).
- The v3 build's runtime state remains **unmeasured**: no v3 dump or trace exists in
  the inventory, and r16d_a has been re-attributed to the r15 build.
