# Round 9 — Full HTC Port Flashed; NVRAM Wall Identified (modem-ver-14)

## What ran
1. **r9-full built**: fresh source-rebuild bin + GGE 4 bands (full tables,
   R5 layout re-anchored to new link — symbol→event offset −8 discovered)
   + UMTS 8 full data tables (row-alignment fix) + 24-site no-asserts.
   sha256 6f549fe3. (TPC port skipped: stock TPC-event scan pattern was
   wrong — type=3 TPC_SET shapes; low priority, ours are generic-equal.)
2. **r9-full flashed** (survived a USB drop mid-sequence): boots, 0
   exceptions, stable — SIM still NOT_READY.
3. **r9-diag flashed** (same + asserts live): DECISIVE —
   - `RFD_MIPIevent.c @FMC` **no longer appears** → the DSP check that
     blocked rounds 4-8 IS satisfied by the full port.
   - But `ephy_rf_error_check.c:171` (para 1,5,0 — the original R2-A
     assert) is BACK → the MD-side ephy check still fails.
4. **Root cause of the remaining failure identified**: ephy validates the
   RUNTIME tables = compiled defaults OVERLAID by phone NVDATA. Phone
   NVDATA still carries stock-W15.06 MIPI data (stale vs V24 layouts).
5. **NVDATA wipe attempted** (all EL*/MT* in NVD_DATA): MD crashed with
   type(2) `swi` fatal — full wipe too aggressive (some records cannot
   self-regenerate; version-linked). Restored from backup.
6. **Recovery verified**: stock modem + restored NVDATA = SIM READY, LTE.
   Phone SAFE on stock. Backups intact: /data/local/tmp/{nvd-backup(79
   files), mipi-nvram-backup2, stock_modem.img, stock_dsp.bin}.

## The remaining problem, precisely
MOLY V24 reads stock-W15.06-written MIPI NVDATA records with V24
layouts → garbage runtime tables → ephy:171 (TX Band5 subband check,
same as day one). Options for next round:
  A. Surgical: wipe ONLY the EL1 MIPI LIDs (EL30..EL6K names from
     nvram_data_items.c) — regenerates from V24 HTC-ported defaults.
     (Round 4 tried 12 files; this time use the full ~90-name list.)
  B. Version-field trick: patch the records' version fields so NVRAM
     treats them as stale and re-inits (needs record layout RE).
  C. NVRAM-default daemon: force reset via engineer mode (*#*#3646633#*#*
     MediaTek engineering mode → clear MD NVRAM) if present on this HTC.
  D. Accept overlay: leave no-asserts (prod) build; the ephy failure is
     dev-validation only — BUT the runtime tables are genuinely wrong
     (stale data), so RF may still misconfigure. Only safe if MD never
     transmits. NOT a path to bars.

## State
- Phone: STOCK modem, SIM READY, LTE (safe baseline).
- MOLY images ready: r9-full/r9-diag (modem-ver-14), all prior builds.
- Branch exp/htc-rf-transplant: source commits 6c3c768, 006b1f8.
- DSP-side: SOLVED. MD-side: ephy+NVRAM data skew — one lever left.
