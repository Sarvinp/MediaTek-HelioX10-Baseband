# ROUND 173-G ADDENDUM — :105/:111/:135 all cleared, :85 remains (modem-ver-173)

## What was done (this addendum, continuing from opencode's r173f trace)

1. **Verified opencode's forensic conclusion and extended it off-device:**
   simulated the bypass pre_scan walk on r173f.elf. Found the exact violation:
   `LTE_Band38_MIPI_BYPASS_TX_DATA` row 5 subband freqs [182, 0, 1820, 1820, 1820]
   → zero freq. BYPASS_TX_DATA_TABLE[1] = B38 → bypass loop slot 0 → para1=1.
   Exact match to observed :105 (2,1,0). (The NVRAM-override hypothesis was
   secondary — the table itself was broken, so the assert fired whenever the
   bypass scan ran at all.)

2. **Identified stock's bypass-table family** by shape (PA-lead, elm=3/port=2/
   usid=0xe, 12 rows): B38 @0x8a74e8, B40 @0x8ac73c, B41 @0x8a6ec8 in the stock
   image. Cross-confirmed against custom's already-correct B40/B41 bypass tables.

3. **Ported stock bypass tables** via lte_custom_mipi_bypass_stock_tables.h
   (B38/B40/B41, 12 rows each + NULL terminator; BandNone bypass = 1-row NULL
   stub) and **replaced the misframed LTE_BandNone_MIPI_TX_DATA** (rows with
   elm=8490/seq=0 from a bad earlier transplant — the documented :85 feeder)
   with a clean 1-row NULL stub via lte_custom_mipi_bandnone_fix.h.
   Old definitions #if 0'd in lte_custom_mipi.c (backup .pre-r173g).

4. **Clean rebuild** (bin/lib + bin/obj wiped; note: after lib wipe a FULL
   `./m remake` is required — `remake custom` alone cannot relink).

5. **Pre-flash verification (all green):** every BYPASS/main/Set1/Set2 table
   walks with terminator, 0 zero-freq rows, 0 seq=0 rows; BandNone TX = stub.

6. **Flashed r173g** (md5 841699d7, 9019136 B) + wiped CALIBRAT (custom modem
   regenerates its own, per the layout-match rule).

## Result — check chain state on r173g
- :105 SubFreq_Zero — **CLEARED**
- :111 SubFreq_Max — **CLEARED**
- :135 TRx_Event_Type — **CLEARED**
- **:85 Data_Seq_Type (0, 2, 0) — REMAINS** (mipi_combine_data cold path,
  combine case 0/invalid with r1=0; para1=2 = second schedule slot).

This matches the r170-addendum prediction. With all DATA tables now clean,
the seq=0 must originate from the TPC_DATA descriptors or PA-section linkage
feeding the combine (both still r49 content) — the documented r172-prep
decode brief applies directly.

## Next (r174)
1. Trace [sp+56]/[sp+60] provenance in mipi_sch_trx_subband_evt_data_configure_process
   (@0x1ebb5c, combine calls @1ebd38/1ebff8/1ec26c) to find which input carries
   the invalid combine case for schedule slot 2.
2. Prime suspects to port from stock next: TPC_DATA tables (24B rows) and
   PA-section per-subband linkage for the offending band.
3. Rebuild clean, simulate pre-flash, flash, re-check chain.
4. On clean boot: CFUN=1 via ATCI → IR-MCI registration → bars.

## Artifacts
- D:\htc-modem\modem-ver-173\ : r173g.img, bypass_walk.py (the simulator that
  found the bug), gen_bypass_hdrs.py, verify_r173g.py, the two new headers,
  source_snapshot/r173g.elf
- Server tree: r173g state, builds green.
- Phone: r173g flashed + custom-regen cal; no service while :85 loops.
  Recovery = stock img + cal wipe/regen (2 min, both backed up).
