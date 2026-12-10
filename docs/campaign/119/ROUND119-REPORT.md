# Round 119 — Stock-Image Readout BLOCKED: Stock Refuses to Boot on Custom NVRAM (modem-ver-119)

## What happened
- Stock image (modem_1_lwgN.img, 8997784B, SSSS header, sha
  cd3e4754...) flashed and booted. Result: MD assert-loop
  (ephy_rf_error_check.c — same EPHY family our r68d patches fix),
  mtkrild never started, NOT_READY throughout, no IMSI anywhere.
- dmesg: ccci_mdinit rejects the image — "md check header not
  exist!" (header size = -368773624 = 0xEA1E... garbage): the stock
  image's header/checksum format is NOT accepted by the custom
  build's ccci_mdinit validation path... (inverted: our tree's
  ccci_mdinit was built expecting OUR header format; stock image
  predates it). The MD boots partially (EPHY asserts = RF code
  running) but the environment (NVRAM/NVD_DATA from our builds)
  mismatches stock expectations → EPHY assert loop.
- Rolled back to r97 immediately; phone READY.

## Conclusion
Stock readout is NOT a flash away — the stock image needs the
stock NVD_DATA/NVRAM environment too (NVD_DATA.stock.tar exists in
D:/htc-modem/ from earlier backup). Full stock environment restore
= deeper surgery on /data NVD partition (risky, needs SP Flash
Tool-level backup first).

## Decision point (for user)
The stock-readout route requires restoring the stock NVD_DATA
partition (we have NVD_DATA.stock.tar). That's a riskier operation
(modem NVD holds calibration/RF data; bad restore = radio dead
until re-flash of NVD). Alternative: keep hunting the custom-tree
read path (usim_ef_info consumers).
- RECOMMENDATION: try NVD restore route ONLY with full partition
  backup first; or continue ver-111-line analysis. User decides.
