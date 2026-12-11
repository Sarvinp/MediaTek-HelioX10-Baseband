# Round 8 — Source Port + Rebuild EXECUTED (modem-ver-13)

## What was done (the full pipeline you ordered)
1. **Re-extracted HTC tables** with corrected enums (PA=3/ANT=2) — full LTE
   event corpus (25 runs) band-mapped via data-row adjacency.
2. **Wrote C source**: 14 LTE event arrays + 13 LTE data arrays emitted
   from stock bytes and patched into `lte_custom_mipi.c`
   (commits 6c3c768, 006b1f8 on exp/htc-rf-transplant).
3. **Rebuilt from scratch**: `PERL5LIB=.:… perl ./make.pl
   'LCSH6795_LWT_L(LWG).mak' new` then `update` (twice — after each port).
   Fix needed: PERL5LIB must include tree root (emigen @INC failure).
4. **GFH-style wrap**: fresh `.bin` wrapped with stock SSSS header (size
   field recomputed) + CHECK_HEADER (md_img_size rescaled) + EEEE tail.
5. **No-asserts patch re-applied by symbol**: 24 ROM sites (veneers +
   EPHY checkers) — link layout was stable, all symbols at same addrs.
   (seg4 EXTSRAM sites skipped — that region isn't file-backed; the ROM
   veneer nops alone proven sufficient in R3-C.)
6. **Flashed and tested** both builds (events-only, then events+data).

## Results — the DSP assert IS GONE
- **RFD_MIPIevent.c:134 @FMC: ELIMINATED** after the event-table source
  port. The failure mode changed to a late (~297s) type-4 data abort —
  consistent with events now referencing row indices that the (then-
  generic) tables didn't fill. After porting the data rows too, boot is
  clean: **0 exceptions at init**, stable RIL, SIM still NOT_READY.
- One late abort persisted at ~297s in both builds (context rotated out
  of the ring buffer both times — not yet captured; kmsg capture ran dry
  because /proc/kmsg on this kernel only emits to the reader that holds
  it, which appears to be loggerd).

## State
- Phone on `modem_1_lwg_n.img.r8b-prod.img` (sha 28a01ce7): HTC events +
  HTC LTE data rows + no-asserts. Boots clean, USIM detected.
- SIM NOT_READY persists — remaining suspects: TPC event/data port
  (stock TPC events differ from ours — only 1 generic copy found in
  stock), UMTS source port (binary-transplanted rows in R5 but source
  still generic), GGE source port (binary tables from R5 build are gone —
  the rebuild reset them! MUST re-port GGE+UMTS binary or source next).
- **IMPORTANT DISCOVERY**: the rebuild reset ALL binary transplants of
  R5/R6 (fresh link). Current build has HTC LTE only. The GGE (2G) tables
  that fixed the R3-A ephy asserts are GENERIC again in source — yet no
  ephy asserts fired because the no-asserts ROM patch covers them.

## Next
1. Port GGE + UMTS + TPC tables to source (generators exist, data
   extracted; GGE needs re-extraction to C from stock @0x89d8cc cluster).
2. Rebuild, wrap, patch, flash — expect the SIM stall to move or clear.
3. Capture the late data abort (mdlog or larger kmsg persistence) if it
   survives the full port.
