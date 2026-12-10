# Round 62 — IMSI Hunt: Legacy Route Dead, Injection Failed, READY Base Restored (modem-ver-62)

## Findings
1. IMSI read chain (MD): `sim_get_ps_info` (reads SST+IMSI) is called ONLY
   from `sim_initialization` — the LEGACY 2G path. The USIM path
   (our card's route) has NO IMSI reader (r61k UDF proof).
2. r62 (force legacy routing @0x4e4da0 bne->b): legacy init runs but a
   USIM (ADF-only) card fails the legacy read phase — never reaches
   ps_info. r62b UDF @ sim_read_imsi: SILENT. Legacy route = dead end.
3. r62c (inject `bl sim_get_ps_info` into the usim ready-tail @0x4f19d4,
   BL verified decoding to 0x4e4198): SIM task CRASH (code 2080/2) at
   each boot — nested-async re-entrancy. REVERTED to r61l.

## Stable state restored
- MD r61l (r52b + pin-stub10 + oracle→0), rild v4 → READY stable 25min+
  (watcher-verified through the whole assert window)

## Remaining options for IMSI (ver-63)
A. Find the USIM-family IMSI reader that STOCK uses: stock works with the
   same USIM card ⇒ stock's usim path DOES read IMSI somewhere. Diff our
   usim_startup_read vs stock's (same lib? different build...) — locate
   stock's USIM IMSI read site and mirror it
B. Queue the read SAFELY: instead of calling ps_info inline, send the ILM
   that legacy uses to trigger it (MSG to SIM task, processed normally in
   its own context — no re-entrancy)
C. AP-side: patch rild GET_IMSI to serve from SIM_IO EF cache (ARM surgery
   on mtk-ril.so, needs finding the requestGetIMSI handler)
