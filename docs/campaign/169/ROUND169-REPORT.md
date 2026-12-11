# Round 169 — ephy:105 SOLVED at source level; :111 next (modem-ver-169)

## The breakthroughs

1. **ephy:105 = EPHY_ErrorCheck_SubFreq_Zero** (from map + stub string walk):
   walk 48B rows until elm==0; every walked row must have all 5 subband
   freqs (u16 @ +8..+40) nonzero.

2. **Why every previous "fresh" build had empty UMTS tables**: the build
   system reused STALE libcustom.a objects. Proof: ul1d_custom_mipi.obj
   extracted from the "fresh" lib had zero values where source had data.
   Fix: delete libcustom.a + touch sources + full remake. Required
   SIM_HOT_SWAP=SIM_SLOT_1 in make/custom_config/LCSH6795_LWT_L(LWG)_EXT.mak
   (line 2400) to resolve sim_reg_hot_plug_cb/eint undefined refs that the
   clean relink exposed. r169_clean.img = first truly-clean build.

3. **The :105 violations were in the LTE MIPI DATA tables** (not UMTS):
   17 violating rows across 9 tables (B1/B3/B5/B7/B8/B39/B40 RX/TX).
   Custom rows had partially-filled subbands + tables that ended without
   a NULL row (checker walked off the end into adjacent data).

4. **Stock LTE table transplant (r169i)**: extracted all 13+1 stock LTE
   MIPI DATA tables from real-phone-backup image (48B rows: u16 elm/port/
   seq/usid + 5x{u16 f, u16 a, u32 d}; elm 1=ASM 2=ANT 3=PA; freq units
   100 kHz). Generated lte_custom_mipi_stock_tables.h, #if 0'd the 14 old
   definitions in lte_custom_mipi.c (BandNone kept - referenced by
   pointer arrays), included new header. Result: 0 SubFreq violations in
   all 22 ELF tables. Flashed r169i.

## Result of r169i flash
- Assert MOVED: ephy_rf_error_check.c:105 -> :111
- :111 = EPHY_ErrorCheck_Subband_MipiTpcSectionData: TPC row0 freq must
  equal ROM expected table @0x6fc6c6[band_value+90] (band-indexed:
  [None,B1,B3,B7,B17,B38,B39,B40,B41,B8,B5...] = lteBandIndArray order).
- para0=1, para1=5, para2=18800: our TPC section freq 18800 vs expected
  (B38 slot expects 25700 => our slot content is another band's data).
- Pointer arrays verified CORRECT in ELF (PA_TPC_SECTION_DATA
  @0xf279c760, TPC_DATA_TABLE @0xf27a3fa8 - all 15 slots right band).
  Earlier "garbage array" reading was my address mixup (0xf279c130 =
  RX_DATA_TABLE_Set2, which legitimately holds those ptrs).
- => remaining delta: the per-band TPC SECTION DATA *contents* (8B rows
  {u16 f, u16 a, u32 d}). Stock TPC sections live interleaved before each
  band's DATA tables in the stock image (e.g. B3 zone @0x8a5b78:
  5 rows {18050..18800, 0x1c, 0x38}). OUR B3/B39 etc sections use
  different freqs (UL-based vs stock DL-based for some bands).

## Next steps (r170)
1. Extract stock per-band PA TPC SECTION arrays (8B rows) - find each
   band's run in stock image (adjacent to its DATA tables).
2. Regenerate LTE_BandX_MIPI_PA_SECTION_DATA source from stock bytes
   (struct: LTE_MIPI_TPC_SECTION_TABLE_T = {u16 freq, u16 ?, 9 x
   {5 x {u16,u16}}} per the BandNone template @line 3033).
3. Also port LTE_MIPI_TPC_DATA tables if check still fails (24B rows).
4. Rebuild, verify violation scan = 0 for TPC too, flash.

## Key addresses (all in built ELF)
- EPHY_RF_CheckRFMipiDataTable 0x1eca70 (gate LTE_MIPI_ENABLE==1 @0xf278033a)
- ephy_check_subband_MipiDataTable 0x1eb990
- mipi_subfreq_pre_scan 0x1eb898 (calls SubFreq_Zero @0x1ecd54)
- ephy_check_subband_MipiTpcSectionData.part.5 0x1eba40
  (ROM expected @0x6fc6c6, +90 x band, +45 x band second region)
- EPHY_ErrorCheck_Subband_MipiTpcSectionData assert = line 111
- lteBandIndArray @0xf2780614 = [0,1,3,7,17,38,39,40,41,8,5,0,0,0]

## State
- Phone: STOCK + good regen cal = WORKING (IR-MCI, bars) - restored end of round.
- Server tree: custom tables stock-derived (r169i state), builds green.
- Files: D:\htc-modem\modem-ver-169\*.py (all analysis scripts),
  r169i.img (flashed once), stock_lte_tables.json, lte_custom_mipi_stock_tables.h
- SIM_HOT_SWAP config change is REQUIRED for any future clean build.
