# ROUND 176 — DECODE STATE (r175 :135 crash) — checkpoint Oct 24 late (R177/178 series)

## STATUS MOVED TO modem-ver-177/REPORT.md
The investigation continued in modem-ver-177 (r177/r178 instrumented series):
- :135 SOLVED (runtime-poisoned pointer arrays; guarded builder slot loads)
- crash walked: :135 -> :85 -> :92 -> data-abort; each rung root-caused
- current blocker: stock EVENT tables extraction (see 177/REPORT.md)

## r176d FLASH RESULT (Oct 24 evening): NEGATIVE — :135 IDENTICAL

## SESSION 2 BREAKTHROUGH (Oct 24 night, REA+IDA on r176b.elf, cont. of 20261020_105420_de5dcb)

### Row-10 paradox RESOLVED — the walker never reads our ELF tables at runtime
- Offline ptr-array audit (rea/ptr_audit_result.txt, correct walker semantics):
  ALL file-backed EVENT tables clean (4/6/2 rows + NULL, break@0). The 99 "CRIMES"
  rows are DATA tables walked with the 12B EVENT format = FALSE positives, ignore.
- .bss section = NOBITS 0xf27b6548..0xf39b0938 covers 0xf39a6xxx-0xf39a7xxx:
  B7/B38/B40/B41 RX_EVENT (+ BandNone_BYPASS_TX_EVENT) are ZERO-INIT, runtime-written.
- ZERO code references to those tables or to Set0/Set1/Set2 arrays (only array slots
  + symtab noise). Set arrays are consumed via DATA descriptors only.

### THE REAL DATA PATH (all binary-decoded this session)
- `EPHY_RF_READ_NVRAM_DATA_ALL` @0x1e9ddc (ephy_rf_nvram_data.c):
  boot: reads 10 top-level LIDs, then DynamicInitMipi(68B desc of BASE arrays),
  optional regen (if EPHY_CUSTOM_DynamicQueryNvramUpdate()==0):
  `ephy_write_nvram_rf_by_band_data` ×6 families ×14 bands, then ALWAYS
  `ephy_read_nvram_rf_by_band_data` ×6 ×14 → **memcpy(table_slot[band], NVRAM record,
  len=size_table[band]) — EVERY LTE MIPI table's runtime content is NVRAM-sourced.
  ELF audits prove LINK-TIME state only.**
- `NvramRFCustomSetting` @0xf277e96c (10×12B) + `NvramRFCustomSetting_MipiByBand`
  @0xf277e90c (6×16B {LID,arr,total,sizetab}) decoded:
  - LID 276=LTE_MIPI_ENABLE (RAM shadow 0xf277f140) ← so MT35/Option-A was the WRONG record
  - **LID 370 = LTE_MIPI_BYPASS_FEATURE_ENABLE → 0xf31e1a26** (solves the two-var mystery:
    0xf277f140 vs 0xf31e1a26 are DIFFERENT vars, LIDs 276 vs 370)
  - LID 280-294 RX_EVENT/band (300B=25 rows, or 60B=5 rows for B3/B17/B8/B5)
  - LID 294-308 TX_EVENT/band (all 300B) | 309-322 TPC_EVENT | 323-336 PA_TPC
  - LID 337-350 RX_DATA | 351-364 TX_DATA
- SIZE audit (rea/size_audit.py): r175/r176b size_table == symbol size everywhere
  (60B slots exactly at B3/B17/B8/B5 = the r174-replaced bands) — NO overread in-image.
  Poison must be in RECORD CONTENT (stale from r174 era or runtime-rewritten).
- Runtime re-pointers: `L1D_CustomDynamicSetRfParams` @0x3870c8 reads **LID 0x78(120)**
  120B (= the MT78 file that self-rewrote "00 ef cd"!) → SetRxData/SetPData/SetMIPIData
  (GGE_MIPI_CTRL_TABLE_SET_ARRAY[idx][1..4] → L1D_MIPI_Table_Update) + restore-data write.
  `UL1CUSTOM_DynamicSetMipiData`: set byte 1→3g off, 2→on+ul1d_dynamicMipiDrdiTableUpdate,
  else assert wcustom.c:1989.
- Custom set machinery: `EPHY_CUSTOM_CustomDataPointerArrayInit_MIPI` @0x1ea4f8 fills
  .bss ptr array @0xF39A6000 with &el1CustomLteMipiEventDataTable+68*i (3 sets×68B @
  0xf27903c0); `EPHY_CUSTOM_DynamicQueryDrdiMipiDataPtr` returns array[CombinedConfigIdx].
- UMTS side (separate, not our .bss): UL1T_MIPI_RxEvt_StoreNvramData LID 1039-1043 →
  UL1D_MIPI_StoreNvramDataToMipiRxEvtTable memcpy 288B + BSI regen.

### PREDICTION (falsifiable)
At least one NVRAM record in LID 280-364 (most likely a 300B TX_EVENT or B1/B7/B38/B39/
B40/B41/BandNone RX_EVENT record) contains: rows 0-9 evt_type∈{1,2}, no zero row,
row 10 evt_type>=3, w0=1 → exactly :135(0,10,1). Stock immune because stock's records
were regen'd from stock tables; custom boots never regen (NvramUpdate!=0) or regen
already happened during r174 with the "TX-content" tables.

### NEXT (concrete, in order) — supersedes previous NEXT lists

## SESSION 2b (Oct 24 late): ROOT CAUSE FOUND + FIXED — r176d building

### Device record audit (phone online, CALIBRAT pulled to nvram-pull/)
- All 33x 302B EVENT records walk CLEAN and content-match r175 ELF tables exactly
  (offset-0 parse; +2B is a trailer). Zero-records = .bss TDD bands. No 62B files.
- PA/DATA records rewritten Oct 21 18:27 (custom regen), EVENT records Oct 14
  (content stable since). NVRAM /data records are NOT the poison. Prediction (a) FAILED.

### THE BUG (source-confirmed, single line)
`EPHY_CUSTOM_DynamicInitMipi` @0x1eb158 swaps BASE array slots from the SELECTED SET's
arrays PER FIELD (table ptr AND size ptr swap independently if set slot non-null).
`LTE_MIPI_TX_DATA_SIZE_TABLE_Set2` (server lte_custom_mipi.c line 8409) is missing
Band38: Band_ind=4 says sizeof(Band39_TX_DATA_Set2)=480 but the pointer table slot
holds LTE_Band38_MIPI_TX_DATA_Set2 (288B). Effect at boot read-back (every boot,
ephy_read_nvram_rf_by_band_data): memcpy(288B table, record, 480) = +192B stomp past
the table into LTE_Band1_MIPI_PA_SECTION_DATA_Set1 @0xf27ac82c; under set switches
(Set1<->Set2) the 480B window lands on Set1's B38 table and bleeds across sets.
regen also persists the 192B tail (PA head bytes) into record LID 355.
- Full-image sweep (rea/size_sweep.py): this is the ONLY size overflow in r176b.
  RX/TX EVENT + RX_DATA + TPC + PA + BYPASS size tables all consistent.
- Stock immune (no Set2/B28 custom edit). Explains crash-on-any-custom-build,
  static audits green (corruption is runtime-only), NVRAM-record oddities.

### FIX APPLIED (server 172.16.150.217, active tree (FDD)...MP.V24)
- lte_custom_mipi.c line 8409: Band39 -> Band38 (backup .r176d.bak)
- r176d build started: FORCE_GEN=TRUE ./make.sh 'LCSH6795_LWT_L(LWG).mak' update
  then pack_bin (procedure from bash history / r176b_build.log)

### NEXT for r176d
## r176d FLASH RESULT (Oct 24 evening): NEGATIVE — :135 IDENTICAL
- Flashed via validated r176-procedure (stock md5 60ec997c preserved as
  modem_1_lwg_n.img.pre_r176d; r176d md5 e8e9b2c3 verified on-device).
- Modem does NOT come up: :135 crash loop from t~110s, paras (0, 10, 1) IDENTICAL
  to r175/r176b/r176c. B38 Set2 size bug was real but NOT the :135 trigger.
- Post-crash elimination sweep (all binary-verified):
  * raw NVRAM partition (mmcblk0p2, 5MB) dumped+audited: records CLEAN, match /data
    mirror + ELF; full-partition walker sweep: no :135-shaped table anywhere.
  * Runtime call graph CLOSED (capstone BL-scan ROM+INTSRAM, veneer-aware):
    DynamicInitMipi/SetRfParams/CustomDataPointerArrayInit* = boot-only callers;
    DrdiMipiDataPtr only consumer = builder; EPHY_ErrorCheck_TRx_Event_Type has
    EXACTLY ONE caller (the walker @0x1ebdac inside configure_process+0x24f).
  * imm_bsi/CW copier: terminator-driven (0xFFFF), cap 30, no overflow.
  * Assert disassembled @0x1ebda4-dac: r1=v47 ROW idx, r2=*(u16*)r4 = w0 of row.
    CONFIRMED: rows 0..9 evt in {1,2} no terminator, row10 evt>=3 w0=1.
  * /dev/mem live-SRAM read: blocked (STRICT_DEVMEM/EIO on MD carveout 0xb2000000+);
    expdb partition = metadata only; "Dump MD EX log disabled" (no SRAM snapshot).
- REMAINING HYPOTHESIS: runtime-only table content corruption from an unfound
  writer (pointer passed via unknown path) OR corrupted walker source pointer.
- NEXT EXPERIMENT r176e (instrumented assert, 2x 2-byte patches @VA 0x1ebda6/aa,
  img payload 0x1ebda6/aa + 0x40 header):
  * 0x1ebda6: ldrh r2,[r4]      (2288) -> ldrh r2,[r4,#6] (3288)  ; r2 = evt of row10
  * 0x1ebdaa: uxth r1,r5        (a9b2) -> mov  r1,r4      (4621)  ; r1 = row10 ptr
  => crash paras become (0, table_row_ptr, evt_value): identifies WHICH table and
  WHAT garbage row 10 holds -> direct fingerprint of the poison source.

## r176d BUILD COMPLETE + VERIFIED (Oct 24, session 2c)
- Server build exit 0 (update target); bin+elf pulled to modem-ver-176 (r176d.bin/.elf)
- ELF check: TX_DATA_SIZE_TABLE_Set2 = [48,480,480,288,480,**288(B38)**,480,288,288,480,48...]
- Byte-diff r176b.img payload vs r176d.bin: EXACTLY 1 functional dword (480->288
  @payload 0x860370) + 2 build timestamps. No other changes in 9MB.
- r176d.img SPLICED (r176b 64B GFH header + r176d bin payload):
  9018464B  md5 e8e9b2c3b4c434df35af09a15caf2b53
  sha256 1b08a78c1372f1cc9921aed91c5aa97d84db8bf9824ccf544576290bd495c57a
- FLASH ON USER OK. Prediction: :135(0,10,1) gone (overflow dead => no runtime
  table corruption); if it still fires, next suspect = runtime rewriters
  (L1D_MIPI_Table_Update / ul1d_dynamicMipiDrdiTableUpdate).

1. Wait build+pack; verify binary diff vs r176b: expect >= 4-byte REAL change
   (Set2 TX_DATA_SIZE slot 5: 480 -> 288) in modem img + elf
2. Pull modem_1_lwg_n.img + .elf to D:\htc-modem\modem-ver-176 (r176d.*)
3. Flash on user OK; watch EE for :135 (expect: gone or moved)
4. If still fires: remaining suspect = runtime rewriters (L1D_MIPI_Table_Update /
   ul1d_dynamicMipiDrdiTableUpdate) - decode next

1. DEVICE (phone FA5C1BJ00501 currently offline — unlock/re-auth adb):
   `ls -l /data/nvram/md/NVRAM/CALIBRAT/` → identify 14×300B + 4×60B record files,
   pull ALL ~300B/60B CALIBRAT records, walk-audit offline with walker semantics
   (break@0, assert@>=3, cap 25 rows). A record with 10+ live rows = SMOKING GUN.
2. If poison record found: fix = force regen (make NvramUpdate 0) or write clean
   record derived from r175 ELF tables (respecting rec format), then boot r175.
   NO image rebuild needed if this confirms.
3. If records all clean: next suspect = runtime rewriters (L1D_MIPI_Table_Update /
   ul1d_dynamicMipiDrdiTableUpdate writing into LTE tables) — decode those.
4. Keep as fallback: EPHY_CUSTOM_DynamicSetRfParams @0x1eb6b4 full decode (344B).


## Assert chain (fully decoded, binary-verified)
- `ephy_rf_error_check.c:135` = `EPHY_ErrorCheck_TRx_Event_Type` @ `0x1eceb8` (r175 ELF)
- Sole caller: `mipi_sch_trx_subband_evt_data_configure_process` @ `0x1ebdac`
- Walker: 25 rows × 12B; per row: `[r4+6]==0` → skip; `==band_filter` → process; else `([r4+6]-1)>1` → assert :135(0, row_idx, [r4+0])
- r175 crash: (0, 10, 1) → composite row 10 had evt_type ≥ 3 while elem_type=1

## EXONERATED (all binary-verified — do NOT re-litigate)
- Static per-band DATA tables: live symbols 528/672B = 11/14 rows stock-exact (the "truncation" was `#if 0` relic code miscounted by the diff tool)
- All 22 static EVENT tables (18 direct + 4 in unmapped-near-NVRAM_LTABLE region): zero rows with evt_type>2
- B5_TX_EVENT live rows decoded: evt_type ∈ {0,1} — valid content, 6 real + 19 NULL rows
- opencode r176 (md5 44c3ea17): INERT (edited #if 0 relics) — crash cadence identical to r175 proves it

## THE BUILDER — `mipi_dram_data_composite` @ `0x1ec5e5` (size 668)
- If `EPHY_CUSTOM_DynamicQueryDrdiEnable()` returns 1: takes DRAM pointers from
  `EPHY_CUSTOM_DynamicQueryDrdiMipiDataPtr()` (NULL fields fall back to static:
  LTE_MIPI_INITIAL_CW / SLEEP_CW / ASM_ISOLATION_DATA)
- Builds 10-band runtime composite:
  - RX_CON @ ERF_MIPI_RX_CON (566B/band) from LTE_MIPI_RX_EVENT_TABLE + RX_DATA_TABLE
  - TX_CON @ ERF_MIPI_TX_CON (646B/band) from TX_EVENT/TX_DATA (post_process calls with arg 1=EVENT phase, 2=DATA phase)
  - Loop counts: 10 bands × 14 iterations (sl==14 exit), inner 10-row inits (cmp #10)
- If `LTE_MIPI_BYPASS_FEATURE_ENABLE == 1` (@0xf31e1a26): third phase appends BYPASS tables into ERF_MIPI_BYPASS_TX_CON @0xf31bf912
- **Conclusion: row 10 garbage can only be created here** — the merge/stride logic in
  `mipi_sch_tx_con_table_post_process` @ `0x1ebe00` /
  `mipi_sch_rx_con_table_post_process` @ `0x1ec2d4` /
  `mipi_imm_bsi_table_post_process` @ `0x1ec240`,
  OR a DRDI-mode composite sourced from runtime DRAM (see next)

## DRDI — the wildcard
- `EPHY_CUSTOM_DynamicInit_DrdiStatus_Read`: `nvram_external_read_data(LID=273/0x111, len 0x111)`
  → `bit0` = DRDI enable flag, `bit15` = second flag (both stored to globals)
- If DRDI is ON, composite = runtime DRAM tables, NOT our compiled ones → would explain
  garbage that exists in NO static table. NVRAM file for LID 273 not yet located by name
  (NVD_DATA files use MTxx_00x names; mapping via AllMap)

## BREAKTHROUGH (late Oct 21): pointer-table slot mismatch candidate
- TX_EVENT pointer tables (15 slots each) extracted & resolved from r175 ELF:
  - base:  [0]BandNone [1]B1 [2]B3 [3]B7 [4]B17 [5]B38 [6]B39 [7]B40 [8]B41 [9]B8 [10]**B5** [11-14]BandNone
  - Set1:  same but [10]=**B28_Set1**
  - Set2:  [4]=**B28_Set2** (B17 absent), [10]=BandNone
- B5 exists ONLY in base set, at slot [10]. Assert args (0, 10, 1) = slot 10 = B5 + elem_type 1.
- Hypothesis: r175's pointer-table layout diverges from stock (esp. Set1/Set2 B17/B28/B5 slots),
  or stock's B5_TX_EVENT shape (rows beyond our 6+NULLs) differs. Valid rows merged into the
  WRONG slot => walker sees structurally-wrong-for-slot data => :135, all content audits green.

## .bss RX_EVENT tables (B7/B38/B40/B41) — resolved
- TDD bands: RX events are RUNTIME-GENERATED (original MOLY design), tables are .bss
  (zero-init; referenced from RX_EVENT_TABLE slots [3]/[5]/[7]/[8] + second ptr cluster
  @0xf279257c-90 region). No ROM immediates touch them → written via pointer-table iteration.
- Static audit can't cover these; generator is stock code (same as stock build).

## DECISIVE EXPERIMENT: bypass=0 build (r176-min)
- r175 with IS_MIPI_BYPASS_FEATURE_ENABLE 1->0 (lte_custom_mipi.h line 73 on server).
- Then ALL :135 walker inputs are audited-clean statics + zero-init .bss (skipped rows).
  - boots+registers => poison was bypass phase only; ship custom w/ feature deferred.
  - still :135 => audit criterion incomplete; hunt moves to TDD RX generator.
- One-line source change, FORCE_GEN build, pack, binary-verify, flash (needs user OK).

## SMOKING GUN (session end Oct 21): NVRAM record MT35_000 (3B) — bypass state PERSISTS
- Live value on phone: `01 01 00` = valid=1, value=1 (BYPASS ENABLED)
- Timestamp 19:43 = REWRITTEN during opencode's r176 crash loop (siblings: 17:40 regen)
  → modem self-persists bypass state; explains why the feature survives image changes.
- Writer found: `EPHY_CUSTOM_DynamicSetRfParams` @0x1eb6b4: computes value from custom-data
  table byte, `strh` -> 0xf277f140, `nvram_external_write_data(LID=0x114=276, 2 bytes)`,
  assert line 1633 on failure. NOTE: 0xf277f140 != builder flag 0xf31e1a26 — two vars;
  must confirm which LID maps to MT35 and which var the composite actually reads
  (0xf31e1a26 readers: 0x1e9fc4/0x1ebdf4/0x1ec22c/0x1ec5d8 + EPHY cluster + 0x483844).
- Defaults generator `nvram_get_eL1_default_value_to_write` @0x48374c: writes the flag
  VARIABLE ITSELF as a 2-byte NVRAM default => record is self-perpetuating on regen too.

## FIX CANDIDATE (pending LID/variable confirmation)
- Write MT35_000 = `01 00 00` (valid=1, value=0) => bypass off at NVRAM level,
  then r175/r176b image boots with composite phase 3 skipped → walker sees only
  audited-clean tables. Prediction: :135 gone, registration on CUSTOM build.
- MUST first: (a) confirm LID276->MT35 mapping (AllMap decode or writer-caller trace),
  (b) confirm 0xf277f140 vs 0xf31e1a26 relationship (same bit? separate flags?).
- Alternative if NVRAM write blocked: find the table byte DynamicSetRfParams samples
  (custom-data descriptor) — but that is likely the lte_custom_mipi tables themselves.

## r176b build status
- bypass=0 #define build: DONE but FUNCTIONALLY IDENTICAL to r175 (only timestamps differ,
  4 bytes) — flag is runtime NVRAM-driven, #define is decorative. Do not flash r176b.

## OPTION A RESULT (Oct 21 23:00): NEGATIVE — and informative
- MT35_000 = 01 00 00 verified on file; r175 flashed (md5 verified); clean single boot.
- :135 (0,10,1) STILL fired from t=115s, same cadence. MT35 NOT rewritten back to 1 this boot.
- Conclusions: (a) MT35/LID276 is NOT (or not only) the record feeding the builder flag, OR
  (b) modem reads this LID from the RAW NVRAM partition — /data file edit never reached it.
  (Writer RAM-shadow 0xf277f140 vs builder flag 0xf31e1a26 duality also unresolved.)
- Phone restored to stock + registered (zero asserts) same night.

## r176c RESULT (Oct 22 early): NEGATIVE but NARROWS THE NET HARD
- Patch: builder phase-3 gate @0x1ec7c2 (packed) forced to movs r3,#0 (bypass phase
  structurally dead, NVRAM-proof). md5 ec6cb4d2. Applied on top of r175.
- Result: :135 (0,10,1) STILL fires — but ~70s LATER (t=185 vs t=115). Patch verified working.
- CONCLUSION: poison is in composite phases 1-2 (main RX/TX paths — code+tables stock also
  uses), NOT the bypass phase. Bypass timing influence: phase 3 work delays the crash.
- NVRAM /data-file edits (MT32/35/78) had zero effect; MT78 self-rewrote to 00 ef cd.
  => /data NVRAM files are NOT the modem's source of truth for these flags. Dead end, closed.

## NEXT EXPERIMENT (r176d, clean single-variable)
- The r174 round REPLACED 4 RX EVENT tables (B3/B5/B8/B17) that had been "corrupted with TX
  content" using a hand-derived "stock RX pattern". That is the only remaining delta in the
  phases-1/2 table set. Server backup `lte_custom_mipi.c.pre-htc-events` holds the ORIGINAL
  MOLY EVENT tables (verified: B5_TX_EVENT 6-row US2OFFCNT original).
- r176d = r175 source with RX_EVENT (B3/B5/B8/B17, base+Set1/Set2 as applicable) reverted to
  pre-htc-events originals. Build, binary-verify (real diffs expected), flash on OK.
- If :135 gone → the r174 "fix" was the poison. If still fires → decode walker para1 source
  precisely (row idx vs slot idx ambiguity) and instrument via EE dump args.

## r176d PREP + WORKING MODEL (Oct 22, night)
- r174's "stock RX pattern" (4 real rows, literals 260/520/130/390, ANT rows) vs original
  MOLY (2 ASM rows + NULL, symbolic LTE_FDD_MIPI_ASM_RX_*0 timings) — revert = r176d candidate,
  BUT a stronger model emerged:
- **COMPOSITE INIT GAP MODEL**: builder zero-inits only 10 slots (cmp #10 loops) per band;
  tables copy few real rows + NULL; walker walks 25 rows → rows beyond copied content +
  init coverage = stale RAM. Row 10 = first uncovered row → :135 para1=10 EXACTLY.
  Explains: static audits green, bypass-independent, phase-3 patch only delayed crash,
  stock immune (different runtime history of that RAM).
- FIX TARGET: extend composite init to cover all 25 EVENT rows (or full 566/646B struct)
  in mipi_dram_data_composite init loops (@0x1ec66c area, RX; @0x1ec702 area, TX) —
  decode exact struct layout first (where are the 25 EVENT rows inside 566B RX_CON?),
  then patch cmp #10 → #25 (or memset full struct) in packed image, same technique as r176c.

## REA+IDA DECODE (Oct 24, r176b.elf in IDA — decompiles in modem-ver-176/rea/)
- Composite struct SOLVED: slot = 16B header + 25 EVENT entries x 6B @+16 + DATA x 8B @+166.
  RX 16+150+50*8=566 EXACT; TX 16+150+60*8=646 EXACT. Bases: RX 0xF31AC38A, TX 0xF31C78EA,
  BYPASS 0xF31BF912 (matches DECODE-STATE landmark). Slot stride 566/646; per-band 10 slots.
- Zero-init is 4 BYTES per slot (2 halfwords @+0/+2), x10 slots = 40B per 5660B band region.
  "cmp #10" = 10 SLOTS, not 10 rows — Init Gap Model as written is WRONG.
- WALKER SEMANTICS CORRECTED: evt_type==0 -> BREAK (not skip). Never reads past terminator.
  Assert :135 only when evt_type>=3. Band_filter never triggers it (1/2 both pass unchecked).
- Walker callers (xrefs, EXACTLY 2): TX post_process 0x1ebe8a + RX post_process 0x1ec35c,
  both only inside builder. Assert fires ONLY during composite build.
- CRITICAL: to assert at row 10, rows 0..9 must be evt_type 1/2 with NO zero row ->
  NO audited static table can do this (B5_TX 6 rows + NULLs breaks at 6).
  => pointer in the offending slot does NOT point at the table we audited.
  Next: dump LTE_MIPI_RX/TX_EVENT_TABLE + BYPASS ptr arrays from ELF, resolve every
  target, audit with walker semantics (break@0, assert@>=3), per-band slot b+1 (elem[0]=BandNone).

## NEXT (concrete, in order)
0. REA+IDA ptr-array audit (see REA+IDA DECODE above) — resolves the :135 row-10 paradox.
1. Decode `EPHY_RF_READ_NVRAM_DATA_ALL`: enumerate every LID it reads + destination var.
   Answers (a) and possibly (b) in one shot.
2. If a second bypass record exists: repeat Option A on it.
3. Check raw NVRAM partition view of LID 276 (via /dev/block/by-name md1 region).
4. OPTION B (independent of NVRAM mysteries): descriptor-level bypass removal in source
   (DynamicSetRfParams computes 0 + composite phase 3 structurally skipped) — build r176,
   binary-verify (expect REAL diffs vs r175, unlike r176b), flash on OK.
5. Fallback: TDD RX_EVENT generator decode (B7/B38/B40/B41 .bss tables).

## NEXT (r176 concrete plan — REVISED by bypass=0 experiment)
1. Extract stock's per-band TX_EVENT tables from the STOCK IMAGE (locate via B5's known row
   content signature; get stock pointer tables by scanning for pointer-run structure)
2. Diff: stock slots vs ours (base/Set1/Set2) + stock B5_TX_EVENT row content vs ours
3. r176 = r175 + corrected pointer tables / B5 shape, stock-exact. Binary-verify. Flash on OK.
4. Fallback if pointer tables match stock exactly: decode walker band-filter source register
   (r6 loop var @0x1ebbae path) for a context bug.

## NEXT STEPS (earlier list, superseded where noted)
1. Read NVRAM LID 273 value on device (via AllMap name lookup, or nvram daemon query) →
   if DRDI bit0=1: that IS the bug class; set 0, no rebuild needed (test r175 after)
2. Disassemble `mipi_sch_tx_con_table_post_process` (0x1ebe00) row-copy loops →
   find stride/source mismatch vs the per-band table layout (esp. TX_EVENT 25-row vs
   composite slot)
3. If builder stride bug found → one-line fix, r176 = r175 + that line, binary-verify, flash
4. B5_TX_EVENT stock-shape port stays as fallback candidate

## Artifacts in modem-ver-176
- r175.elf (full), r175_syms.txt, r175_sections.txt, evt_audit.py
- lte_custom_mipi.broken.c (opencode v1 forensic), lte_custom_mipi.r175.c (pristine copy)
- lte_custom_mipi_stock_tables.h (stock reference)
- Full-disasm of :135 caller pulled from server /tmp/full_disasm.txt
