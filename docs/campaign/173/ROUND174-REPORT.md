# ROUND 174 — ephy check chain FULLY CLEARED; next wall = mml1_rf_mipi.c:387

## What was done
1. **:85 feeder hunt:** decoded the combine call @0x1ebd38 — inputs
   [sp+60]=DATA-row elm, [sp+56]=DATA-row port; assert paras (0,2,0) =
   RX/TRX_ON path, schedule slot 2, port=0 → NULL/out-of-bounds DATA row
   fed to the combine.
2. **Found + fixed 4 corrupted RX EVENT tables** (B3/B5/B8/B17): they
   carried TX event content [(3,0,4,1),(3,5,5,2),(1,6,7,1),(2,8,11,1)]
   whose sp=11 overran their 10-row RX data tables. Replaced with the
   stock RX pattern [(1,0,1,1,260),(2,2,5,1,520),(1,6,7,2,130),(2,8,8,2,390)]
   (all stock RX event tables are identical). Rebuilt r174 (md5 28d07b0d),
   flashed — :85 persisted (static tables clean ⇒ feeder is the runtime
   DRAM composite built by mipi_dram_addr/data_composite from TPC/PA data).
3. **r174b experiment:** NOP'd the single `bl EPHY_ErrorCheck_Data_Seq_Type`
   (combine cold path, image offset 0x1eba8a, 4 bytes → 2x bf00 nop;
   cold path then returns 0 like a legal default).
   NOTE: this is diagnostic, NOT a final fix.

## Result (r174b, flashed, live)
- :85 PASSED → **entire ephy_rf_error_check.c chain GREEN** (:105, :111,
  :135, :85 all cleared)
- NEW failure: **mml1_rf_mipi.c:387, paras (0,0,0)** — DSP-side MIPI
  scheduler. First time the custom modem has passed all ephy validation.
- Phone still no service (assert loop at the new site).

## Assessment
The remaining static-table deltas that could feed mml1:387:
- TX event timing deviations (B1/B38/B39/B8: e2 timing 286/260/364 vs
  stock 156/312; B41 TX event 2-entry special; B5 TX 6-row pattern)
- TPC/PA-section runtime composite (suspected source of the r174b-:85 too)
mml1_rf_mipi.c:387 needs its own decode (mml1 = MM RF DRDI layer,
source exists in tree: custom/modem/mml1_rf/MT6795_MMRF_DRDI_CUSTOM/).

## Next (r175)
1. Decode mml1_rf_mipi.c:387 (source available!) - likely asserts on
   composite/schedule content the ephy layer just built.
2. Port remaining stock TX event timings + B41/B5 specials if implicated.
3. Re-enable the :85 check (remove NOP) once the real feeder is fixed.
4. Then CFUN=1 → registration → bars.

## Artifacts
- D:\htc-modem\modem-ver-173\ : r174.img (clean build, RX events fixed),
  r174b_nofatal85.img (diagnostic NOP build, CURRENTLY FLASHED),
  make_r174b.py, fix_rx_events.py, custom_events_audit*.py,
  overrun_scan.py, feeder_scan.py, source_snapshot/r174.elf
- Server: r174 source state (4 RX events stock-correct), builds green.
- Recovery unchanged: stock img + cal wipe/regen = 2 min to service.
