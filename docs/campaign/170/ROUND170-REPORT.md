# Round 170 — :111 solved, full EPHY check-chain mapped, MDBIN placement issue found (modem-ver-170)

## What was accomplished

1. **:105 (:111) wrapper semantics fully decoded** (all from disassembly of the r170b ELF):
   - `mipi_subfreq_pre_scan` (0x1eb898) walks every band's TX/RX DATA tables (48B rows,
     freqs at +8..+40, rows until elm==0) and collects the DISTINCT sub-band frequencies
     into per-slot 24-byte collector groups (max **10 unique freqs** per slot).
   - `EPHY_ErrorCheck_SubFreq_Zero` = line **105**: a walked row contains a zero freq.
   - `EPHY_ErrorCheck_SubFreq_Max` = line **111**: an 11th distinct freq found.
   - Assert wrapper paras: (para0=direction [1=TX scan, 0=RX, 2=bypass], para1=slotIdx+1,
     para2=offending freq value).
   - Runtime path `mipi_sch_trx_subband_evt_data_configure_process` (0x1eba95) additionally
     calls `SubFreq_Lower_Bound` (:92), `SubFreq_Upper_Bound` (:99), `TRx_Event_Type` (:135),
     and (via other functions) `Data_Seq_Type` (:85).

2. **r170a (r169i + explicit PA_TPC pointer array) flashed** → assert moved :105 → **:111
   (1, 5, 18800)** = SubFreq_Max at slotIdx 4 → array[5] = **LTE_Band38_MIPI_TX_DATA**: the
   r49 table had 18 walked rows (missing NULL terminator!) with **15 distinct freqs** —
   11th = 18800. Exact simulation match.

3. **B38_TX fixed** (13 stock rows + NULL terminator appended — matches stock 0x8a3c68
   layout exactly). Rebuilt (r170b). Full simulation: ALL slots TX/RX = ≤10 uniques, 0
   zero-freqs, PA sections OK vs ROM table (w[90+v]/w[135+v] = UL start/end per band value).

4. **r170b flashed** → assert moved to **:105 (1, 10, 0)** — TX scan, slotIdx 9,
   array[10] = B5_TX — but the image bytes are verified clean (ELF == image byte-exact;
   zero-scan across all TX/RX tables and all Set1/Set2 arrays = clean).

5. **Check-chain mapped by stepwise wrapper neutralization** (image-level `bx lr` patches):
   - Zero (:105) suppressed → **:111 (1, 10, 26415)** — 26415 is a B41-family freq.
   - Max (:111) suppressed → **:135 (0, 1, 3)** = TRx_Event_Type: merged schedule entry
     contains module type 3 (PA) where only {1,2} (ASM/ANT) are allowed.
   - TRx_Event_Type (:135) suppressed → **:85 (0, 4, 0)** = Data_Seq_Type.
   - NOTE: US2OFFCNT(N) = N×26, so our EVENT tables are stock-identical in content
     (312/520/286/156 ✓). The failure is in the RUNTIME MERGE, not the static tables.

6. **Key deduction**: r170a's assert matched ELF content exactly; r170b (+48 bytes in
   B38_TX) does NOT — the modem sees data displaced into B41-family content. The +48-byte
   CACHED_EXTSRAM growth appears to break the MDBIN section placement at load time
   (the image ROM region shows a +0x40 shift vs ELF vaddrs; loader places sections
   position-dependently). This is a **build/pack-layout constraint**, not a data error:
   CACHED_EXTSRAM growth must respect the MDBIN/loader alignment (reserve = MODEM_RESV).

## State at round close
- Phone: **STOCK restored, IR-MCI registered, signal 12 — safe baseline ✓**
- All r170 artifacts preserved: `D:\htc-modem\modem-ver-170\` (scripts, r170.img,
  r170_nofatal*.img, patched server tree with B38_TX NULL fix + stock PA sections).
- Server tree: r170b state (B38_TX NULL fix in, stock PA sections in, builds green).

## Root-cause model (current best)
The r49 port's data is now structurally correct for: DATA tables (stock ✓), PA sections
(stock ✓), B38_TX terminator (✓). The remaining :105/:111/:135/:85 chain fires because:
(a) the merged per-band schedule still contains raw PA(3) entries — the PA expansion
depends on the **TPC_DATA tables (24B rows, still r49)** and possibly other unported
families; and/or (b) the +48-byte CACHED_EXTSRAM growth displaced loaded sections
(MDBIN placement constraint).

## Next steps (r171)
1. **Resolve the MDBIN placement constraint first** (blocking everything else):
   - Option A: keep CACHED_EXTSRAM size UNCHANGED from the last known-good-loading build
     (r170a layout) by balancing +48 bytes with an equal reclaim elsewhere in the same
     section (e.g., trim one junk row from an unused r49 table), then verify the assert
     pattern returns to "matching ELF" behavior.
   - Option B: find the MDBIN section table / loader expectation (MODEM_RESV) and raise
     the reserve so growth is legal.
2. **Transplant TPC_DATA tables** (24B rows) from stock per band (adjacent to PA
   sections in the stock image) — required for the PA-event expansion in the merge.
3. Re-run the check chain on a CLEAN build (no wrapper nops). Expected order:
   :105/:111 must stay gone, then :135/:85 should clear once TPC_DATA is stock.
4. Only after a CLEAN boot: CFUN=1 via ATCI → registration on IR-MCI → bars.
5. Keep stock + regenerated CALIBRAT as recovery baseline (unchanged).

---

# ROUND 170 ADDENDUM (clean rebuild + calibration discovery, 2026-10-18)

## 1. Clean rebuild performed (per build-hygiene review)
- Full wipe of build/LCSH6795_LWT_L/LWG/{bin/lib, bin/obj, bin/log, tmp, dhl} + all MDBIN outputs.
- Rebuild completed after restoring dhl/database/log2SD_Catcher_filters.ini from
  service/dhl/database/XDD/ (required cgen input).
- Fresh chain verified: lte_custom_mipi.obj 13:17:38 -> libcustom.a 13:17:40 -> ELF 13:18:04 -> bin 13:18:08.
- Result sizes differ from the incremental r170b build (ELF +120 B, bin +240 B) — confirming the
  incremental artifacts were not identical to a clean build. Lesson recorded.

## 2. MDBIN placement VERIFIED (earlier 'displacement' theory disproven)
- ELF program headers: LOAD segment PhysAddr = offset inside the MDBIN payload
  (CACHED_EXTSRAM vaddr 0xf276d000 -> payload 0x833cf8; ROM vaddr 0 -> payload 0).
- r170b .bin content cross-checked at PhysAddr offsets: B5_TX/B38_TX/PA sections/arrays all
  byte-exact vs ELF. The modem DOES receive the exact linked image.
- Method note: compare payload offsets (subtract the 64-byte SSSS header), never file offsets.

## 3. ROOT CAUSE OF :105 (1,10,0) FOUND: NVRAM calibration layout mismatch
- r171 (clean rebuild, no patches) flashed: identical :105 (1,10,0).
- Single-variable experiment: CALIBRAT cleared (backup: /sdcard2/calibrat_pre_r171),
  custom modem regenerated its OWN calibration (202 records; stock regen had 284).
- RESULT: :105 AND :111 GONE. The stock-generated CALIBRAT records were applied onto the
  custom modem's table layout at runtime and stomped sub-band freqs (zero + B41-family
  values appearing inside B5_TX). The custom-generated cal matches the custom layout.

## 4. Current blocker: :135 (0, 1, 3) = EPHY_ErrorCheck_TRx_Event_Type
- The merged per-band sub-band schedule keeps a raw module-type 3 (PA) entry at schedule
  index 0; valid merged types are 1 (ASM) / 2 (ANT).
- Our EVENT tables are stock-identical (US2OFFCNT(N) = N*26; 312/520/286/156 match).
- Prime suspect: the PA-event expansion consumes the band's TPC_DATA descriptors
  (LTE_MIPI_TPC_DATA_TABLE, still r49 content) and/or PA-section linkage per sub-band.
- Next: transplant stock TPC_DATA tables per band (adjacent to stock event tables, e.g.
  B1 events @0x8a5878, B5_TX_DATA @0x8a5908 in the stock image), rebuild CLEAN, retest.

## 5. State
- Phone: custom r171 + custom-regenerated CALIBRAT (202 records), EE loop at :135.
  Stock image backup: /data/local/tmp/stock_restore.img + D:\htc-modem\real-phone-backup\.
- Cal backup: /sdcard2/calibrat_pre_r171 (stock-regen), /sdcard2/calibrat_good_regen (older).
- Clean build artifacts: server bin/ + D:\htc-modem\modem-ver-170\r171.img (md5 b285f33a).

---

# ROUND 171 ADDENDUM (2026-10-18, continued)

## Clean-rebuild protocol (mandatory from now on)
- ALWAYS wipe bin/lib + bin/obj before rebuild; never trust incremental artifacts.
- ALWAYS verify the final .bin against the ELF via program-header PhysAddr mapping
  (bin_offset = PhysAddr) before packing; verify the flashed image by pulling it back
  and hashing.
- cgen needs dhl/database/log2SD_Catcher_filters.ini — restore from
  service/dhl/database/XDD/ if the dhl dir is ever recreated.

## Check-chain progress (each fix verified byte-level before flash)
1. :105/:111 (pre-scan zero-freq / >10 uniques) — SOLVED (stock DATA tables + PA sections
   + B38_TX terminator).
2. **NVRAM cal root cause CONFIRMED**: stock-regen CALIBRAT (284 rec) applied onto the
   custom layout corrupted table rows at runtime (zero freq in B5_TX walk). Clearing
   CALIBRAT and letting the CUSTOM modem regenerate (202 rec) eliminated :105/:111.
   => The custom modem MUST run with its OWN regenerated calibration.
3. :135 (TRx_Event_Type) — root cause: the runtime walks a FIXED 25 x 12B event-entry
   array; entries with trx==0 are skipped, trx in {1,2} OK, anything else asserts with
   para2 = entry type. r49 event tables were short (3-6 entries, no padding) -> walk hit
   adjacent objects. FIX: pad ALL 66 live EVENT tables to 25 entries with zero rows
   (type=0/{0,0}/trx=0 -> skipped). VERIFIED: :135 gone.
4. TPC_DATA tables: TDD bands (B7/B38/B40/B41 x3 sets) were 60B (DATA0/DATA1/NULL) —
   missing the DATA2 row; fixed to stock 80B (DATA0/1/2/NULL). BandNone_TPC_DATA was a
   1-row stub; stock has 3 PA_SEC rows (DATA0/1/2) — fixed.
5. CURRENT BLOCKER: :85 (Data_Seq_Type, paras 0,2,0) from mipi_combine_data's cold path —
   a merged MIPI entry carries seq=0 at combine index 1. Needs decode of the seq source
   in the PA/TPC merge (mipi_combine_data + its caller args).

## Build-state
- Server tree = r171d source (all fixes in), builds green.
- r171d.img (md5 72efb974) = last test build; flashed, confirmed :135 cleared, :85 remains.
- Phone restored to STOCK + fresh stock-regen cal: IR-MCI registered, signal 18.

## Next (r172)
1. Decode mipi_combine_data argument chain (called from
   mipi_sch_trx_subband_evt_data_configure_process @1ebd38) — find which input carries
   seq=0 for combine index 1 (suspects: TPC_DATA descriptor seq field handling,
   PA-section row linkage, or the LTE_REG_W constant encoding).
2. Fix at source, clean rebuild, flash, expect :85 clearance -> next check or BOOT.
3. On clean boot: CFUN=1 via ATCI, IR-MCI registration, bars.

## ROUND 171 final decode notes (r172 prep)
- The event-configure function has TWO callers:
  * mipi_sch_tx_con_table_post_process (call @1ebe8a)
  * mipi_sch_rx_con_table_post_process (call @1ec35c)
- The expected-trx argument = direction-selected: r7==0 -> 1 (TRX_ON), else 2 (TRX_OFF).
  Event walk semantics per 12B entry: trx==expected -> build schedule row;
  trx in {1,2} (wrong direction) -> skip silently; anything else -> :135 assert with
  paras (0, band+1, entry-type).
- :85 (Data_Seq_Type) fires inside mipi_combine_data's cold path (case-1 > 4 unsigned,
  i.e. combine case = 0 or >5). Combine args: r0=[sp+60] (event-entry u16 @0), r1=[sp+56],
  r2/r3 from the matched collector entry (+2 u16, +4 u32). Assert paras: (stack byte,
  stack u16 +1, combine's r1 = 0 at failure).
- r172 opening question: why does the combine receive an invalid case / r1 = 0 —
  trace [sp+56]/[sp+60] provenance in the configure function (which event entry field
  or collector field feeds them) and which band/subband triggers it (para1 = 2 -> the
  second schedule slot).

## Current build inventory
- r171d.img = clean build with: stock DATA tables, stock PA sections, B38_TX NULL,
  TDD TPC_DATA DATA2 rows, BandNone_TPC_DATA 3-row port, all 66 EVENT tables padded
  to 25 entries, custom-regen CALIBRAT. Assert state: :85 only.
- Phone: stock (IR-MCI, signal 18). Recovery images: /data/local/tmp/stock_restore.img,
  D:\htc-modem\real-phone-backup\. Cal backups on /sdcard2.

---

# ROUND 172 CLOSING NOTES (2026-10-18 evening)

## Fixes landed in the source tree (all verified in r172d build)
1. TDD TPC_DATA tables (B7/B38/B40/B41 x sets): DATA2 row added (80B, stock-format).
2. BandNone_TPC_DATA: 3 PA_SEC rows ported from stock cluster @0x8ab8a4.
3. All 66 live EVENT tables padded to 25 x 12B entries (trx=0 rows are skipped by the
   runtime walk — decoded from mipi_sch_trx_subband_evt_data_configure_process).
4. BandNone_TX/RX_DATA: real rows transplanted (B5 copies; TX 13 rows, RX 9 rows).
5. Bypass feature DISABLED: IS_MIPI_BYPASS_FEATURE_ENABLE 1 -> 0 (lte_custom_mipi.h:73).
   Stock default = 0; our r49 port had it enabled, causing the whole bypass check family
   to run against stub tables. CAUTION: .h changes do NOT recompile ephy_rf_custom_data.c
   under make update — FULL lib/obj wipe required (verified gate=0 via .bss placement).

## Assert chain evolution across r171d -> r172d
:105(1,10,0) -> :135(0,1,3) -> :85(0,2,0). Each layer fixed at source. The :85 survives
bypass-disable, so it is in the MAIN merge: mipi_combine_data receives a data-row seq=0
for combine-slot 1 (paras (0,2,0); Data_Seq_Type asserts case in 1..5).

## CRITICAL LAYOUT CORRECTIONS (for future analysis)
- UMTS (UL1) data tables: 68-BYTE rows {elm, port, seq, usid, 5 x {f, 0, a, 0, d}}.
  The r172 session's "UMTS tables are garbage / seq=0" findings were WRONG — an audit
  artifact from using the 48-byte LTE stride on 68-byte UMTS rows. ul1d_custom_mipi.c
  content is stock-identical since r67 (whitespace-only diffs). UMTS event tables:
  16 x 12B {elm, {start, stop}, evt_type, evt_offset} — entry fields {start=0, stop=0}
  were misread as "seq=0, usid=1". DO NOT "fix" the UMTS tables based on the r172 notes.
- Event tables: 25 x 12B {mipi_elm_type, {a, b}, trx, cnt}; trx=0 rows skipped.
- LTE DATA tables: 48B rows {elm, port, seq, usid, 5 x {f, a, d(u32)}}; combine case =
  the row's seq field; Data_Seq_Type asserts seq in 1..5 (seq=2 = PA-combine handler).

## :85 remaining-analysis state
mipi_combine_data cold-path asserts when case-1 > 4 (case 0 or >5). case = u16 @
data_row+4 of the row selected as arg4 + 48*event_field1. All LTE DATA tables audit
clean (seq=2). Open question: which arg4/event combination yields seq=0 — candidates:
arg4 pointing at a non-primary table (Set1/Set2/BYPASS bases), or an event whose
field1 exceeds the table's real rows (row-index into the zero padding region between
tables — the padding rows ARE 48B zero... wait, EVENT padding is 12B; DATA-table
inter-table gaps have NO such padding; a row-index overflow reads the NEXT object).
Next step: for every event entry (all bands, all tables), check field1 (data row idx)
against the referenced table's real row count; flag overflows. Then fix the offending
event tables at source.

## r172 next-step (concrete, verified approach)
The :85 seq=0 row is most likely read via an event whose data-row index (field1)
overflows the referenced table's real row count (reading the next object / gap = zeros).
Concrete plan:
1. Parse all 66 EVENT tables; for each entry extract field1 (u16 @+2).
2. For the band each table belongs to, get the REAL row count of the corresponding
   TX/RX DATA table (rows until elm==0).
3. Flag every entry with field1 >= real_rows. Fix those event entries at source
   (correct the row index or remove the entry).
4. Clean rebuild (full wipe), flash, clear CALIBRAT (custom regen), test.
This is a pure source-data audit — no prebuilt decoding needed.

---

# ROUND 172 CLOSING (2026-10-18 late)

## Fixes landed this round (all in current source tree)
1. **:135 SOLVED**: all 66 EVENT tables padded to 25 x 12B entries (atomic_r172b pass A).
2. TDD TPC_DATA DATA2 rows + BandNone_TPC_DATA 3-row port (from stock cluster @0x8ab8a4).
3. **IS_MIPI_BYPASS_FEATURE_ENABLE 1 -> 0** (lte_custom_mipi.h:73; stock default = 0).
   CAUTION CONFIRMED: .h-only changes do NOT recompile ephy_rf_custom_data.c under
   'make update' — full bin/lib+obj wipe REQUIRED (stale obj kept gate=1 otherwise).
4. BandNone_TX/RX_DATA populated with B5 rows; zero-freq tail row repaired.
5. B17_RX_DATA extended 4 -> 9 rows; B5_TX_DATA audit (12 rows vs stock 13) identified.

## Assert chain: :105 -> :111 -> :135 -> :85. Current: :85 (0, 2, 0)
FINAL DECODE: :85 = Data_Seq_Type in mipi_combine_data's cold path. The UMTS event
tables (ul1d_custom_mipi.c, UMTS_MIPI_TX_EVENT_UMTSBand1/2/5/8) reference data rows
via {start, stop} pairs: Band1 = (0,0), (1,4), (5,6) — but UMTS_MIPI_TX_DATA_UMTSBand1
has only 3 data rows. Entries (1,4) and (5,6) read past the table = zero rows = seq=0
-> assert with paras (0, entry-idx-related, 0).
The UMTS RX side: UMTS_MIPI_RX_DATA tables are the r168 '72-pair transplant' wreckage
(rows structurally broken: stock values dumped without row framing).
NOTE: the UMTS event tables themselves are UNCHANGED since r67 (original port content).

## r173 plan (single focused work item)
1. Reconstruct UMTS_MIPI_TX_DATA_UMTSBand1/2/5/8 + UMTS_MIPI_RX_DATA_UMTSBand1/2/5/8
   with correct row framing: rows = {elm, port, seq=2, usid, 5 x {f, a, d}} sized to
   cover every event {start, stop} reference (>= 7 rows for Band1 given (5,6)).
   Value sources: the r168-transplanted stock values (freqs are stock-correct) reframed
   into proper rows; cross-check against the MT6169 UMTS reference if available.
2. Audit ALL UMTS event {start, stop} refs vs final row counts (like the LTE field1 audit).
3. Clean rebuild (full wipe), flash, CLEAR CALIBRAT, test.
4. Then: CFUN=1, IR-MCI registration, bars.

## State
- Phone: STOCK + fresh stock-regen cal, IR-MCI registered (voice reg 1). SAFE.
- r172d.img (md5 cffdb302) = last test build (all LTE fixes + bypass off + UMTS broken).
- All analysis scripts in D:\htc-modem\modem-ver-170\.
- Source backups: lte_custom_mipi.c.{r171c,r172}.bak, ul1d_custom_mipi.c.r67bak.
