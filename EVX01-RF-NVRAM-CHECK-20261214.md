# EVX01 — RF/NVRAM record check (RX Data LID 0x151) and session log — 2026-12-14

## Purpose
Follow-up on the RX Data block write-path finding (`ephy_read_nvram_rf_by_band_data`:
NVRAM record read into a temp buffer, then memcpy to the Band-1 destination
0xF279A88C, 432 B = 9 x 48-byte records; RX Event LID 0x119 -> 0xF2798EF0, 300 B).
Open question: was the zeroed record (index 4, 0-based 3..4) zero in the NVRAM
read data, or was it zeroed later in RAM?

## Inputs (all hash-trackable, on-device reads via su+cat/exec-out)
- Flash #17 EE dump: `MDLog1_2026_1214_011153_EE_ASSERT/MDLog1_2026_1214_011203.bin` (92,842,262 B, EDBGINFO)
- Flash #15 reference EE dump: `MDLog1_2026_1213_221958/MDLog1_2026_1213_221938.bin` (94,226,959 B, EDBGINFO)
- NVRAM trees pulled: `/data/nvram/` root (`AllFile` 440,280 B, `AllMap` 42,320 B),
  `/data/nvram/md/NVRAM/NVD_DATA/` (132 files), `/data/nvram/md/NVRAM/CALIBRAT/` (321 files, 818 KB),
  `NVD_CORE` (2 x 108 B — not RF). Note: `AllFile`/`AllMap` live at the `/data/nvram/`
  root (AP domain), not under `md/NVRAM/`.
- EXTSRAM mapping reused: file offset 0x13B71FC <-> VA 0xF276D000..0xF39AF130.

## Findings

### 1. The 0xF279A88C block is runtime RX context, not the calibration copy
Record maps (nonzero bytes per 48-byte record), flash #17:
`[(0,18),(1,16),(2,16),(3,0),(4,5),(5,15),(6,16),(7,21),(8,16)]`
- Content = frequency/value pairs (`0x5302,0x0c, 0x5398,0x0c, 0x542e,0x0c, 0x54c4,0x0c ...`)
- Same VA in flash #15 has DIFFERENT content (`0100 0300 0200 0b00 1c52...`, nz=81/432,
  records 4..8 fully zero) — a build-independent static copy would be identical.
- Therefore the zeros at records 3..4 there are inactive runtime slots, present in
  #15 as records 4..8, and are NOT evidence of a bad NVRAM read.

### 2. The NVRAM-sourced 9x48 calibration table IS loaded in flash #17
A populated 9x48 table exists in both dumps, shifted between builds
(#15 @0xF279A2AC, #17 @0xF279A3AC, i.e. +0x100 in the #17 layout):
identical populated-record shape `[(2,4),(3,35),(4,19),(5,19),(6,22),(7,19),(8,19)]`.
Match against CALIBRAT candidates: `ULB1_000`/`ULB0_000`/`UL1A_000`/`UL13_000`.../
`EL6J_000`/`EL6I_000` all score **314/432 equal bytes at file offset 48**
(the files share one template payload of 432 B after a 48-byte header).
=> the NVRAM->RAM copy completed under flash #17; the file-side data is populated.

### 3. RX Event block difference is a boot-phase effect
`RX Event @0xF2798EF0`: #15 = populated (nz=22/300, event codes `01 00 00 00 01 00 01 00...`),
#17 = ALL ZERO. Consistent with the flash #17 pre-SIM crash: NVRAM loads (early) ran,
RF/USIM runtime never started. Not a data-source problem.

### 4. NVRAM writes happened during the #17 crash loop
`CALIBRAT/MT0K_006` (466 B) and several NVD_DATA records have mtime 2026-12-14 01:20 —
inside the flash #17 crash-loop window. The modem checkpointed records during the
loop. MT0K_006 itself is fully populated (records 31-33/48 nonzero) and is NOT the
source of the 0xF279A88C block (best cross-match only 121/432).

## CORRECTION (supersedes the conclusion below) — dump base error
The fixed EXTSRAM file offset 0x13B71FC is valid for the 94,226,959-byte dump family
(r14/r15/#15) but NOT for the 92,842,262-byte #17 dump, whose region layout is
shifted by **+0x130**. Proven empirically: four independent pointer slots holding
0xF279A88C / 0xF2798EF0 sit exactly 0x130 apart between the two dumps
(#17 @0x13DD708/0x13E2F50/0x13DD7BC/0x13E15EC vs #15 @0x13DD5D8/0x13E2E20/0x13DD68C/0x13E14BC).
Verified bases: **#15 = 0x13B71FC, #17 = 0x13B732C** (the second AI's correction confirmed).
The #17 dump also contains duplicated regions (the RX pointer values appear twice more at
0x258FE.., 0x37D54..) — those copies are not independent evidence.

### Corrected findings
- RX Event @0xF2798EF0 (300 B): IDENTICAL in #15 and #17
  (`010000000100010004010000020002000500010008020000`, nz=22/300). The earlier
  "all-zero in #17" was the misaligned artifact.
- RX Data @0xF279A88C (432 B): IDENTICAL in #15 and #17, recmap
  [(0,24),(1,19),(2,14),(3,24),(4,0),(5,0),(6,0),(7,0),(8,0)], nz=81/432.
- Source identification by exhaustive scan (321 CALIBRAT files, all offsets):
  **EXACT 432/432-byte match = `CALIBRAT/EL52_001` at file offset 0**
  (md5 `26a65219c27ea93405904715aa91ee1e`). Sibling records EL53/EL55/EL57/EL5A/EL5B_001
  match 387/432 (same template, other bands); EL52_003 matches 403/432 @offset 240.
- **EL52_001 record 4 (bytes 192..240) = all-zero on disk**, identical to RAM.

### Corrected conclusion
The block is a static loaded configuration, not runtime state (bit-identical between a
booted run and a pre-SIM crash run). Record 4 is zero **in the NVRAM source file itself**;
the RAM copy is faithful (432/432). No RAM-side zeroing occurred.
Whether zero records 4..8 are a defect or the factory template norm needs a reference:
the sibling-band files share the same shape, while the second AI's Band-1 event range
(2..5) suggests an active slot should be populated. The data-level origin question is
closed: **the zero comes from the calibration file**.

## Execution-path check (the second AI's follow-up question)
Question: did #15 execute the same Band-1 RX event (range 2..5)?

Config level: the RX Event and RX Data blocks are bit-identical between #15 and #17
(corrected bases) — same configuration loaded in both runs.

Trace level:
| metric | #15 capture (r16d_a) | #17 capture (MDLog1_2026_1214_011058) |
|---|---|---|
| `[NG DNL]` lines total | 314 | 0 |
| `MMRF_TX_DNL[..]` / `gainrf_idx/gainvgarf` | present (TX DNL sweep) | 0 |
| `Band=1 Start !` / `Band=1 End !` TX-DNL markers | 1 pair | 0 |
| **MMRF_RX / RX_DNL / MIPI / rfc markers** | **0** | **0** |
| "AudioTask Wait EL1 RF Init" | 491 (init completed) | 228 (init never completed) |
| L1usim_Reset OK | 2 | 0 |

Interpretation (corrected per the ELF check by the second AI):
- The `[4G DNL]`/`[NG DNL]` lines come from `ul1d_mmrf_rfc_get_dnl_offset` and
  `ul1d_mmrf_rfc_get_tx_dnl` — i.e. the **TX DNL** stage. They prove #15 progressed
  through the Band-1 **TX DNL** stage (the `Band=1 Start !`/`End !` markers frame the
  sub-sweep). They are **not** evidence of the RX event execution.
- **The RX event (range 2..5) execution in #15 = UNCONFIRMED**: no direct RX-side
  marker exists anywhere in the #15 capture (MMRF_RX/RX_DNL/MIPI/rfc = zero hits).
  The DNL count must not be substituted for it.
- Per the second AI's dump analysis, #17's Band-1 RX/MIPI path **reached record 4
  and asserted there** — so the two runs clearly differ in boot progress, but the
  same-RX-event comparison remains open.
- `[@DHL2ELT] Invalid database signature` appears in both runs (3-4 vs 6-7) and does
  not by itself explain the different outcome.

Mapping trace evidence (still valid):
- #17 trace contains `[CCCI_FS CMPT_Read] ... CALIBRAT\EL52_001` twice (lines 35633/36095,
  inside the boot sweep `EL45_002, EL46_002, EL52_001, EL53_001, EL54_001`) — direct
  evidence of the file being opened by the modem; supports LID 0x151 -> EL52_001.
- The EL31_000 read time and the #15 boot-time reads fall outside both capture windows;
  unknown from these captures.
- A healthy EL31_000/EL52_001 pair from the same RF variant remains the required
  reference for the separate calibration-validity question.

## Corrections (second review round) + complete-pair analysis

### DNL accounting corrected
- #15 DNL lines: **191 x `[4G DNL]` + 119 x `[3G DNL]` = 310** (the earlier 314
  included 4 fragment shapes).
- The 4G Band-1 evidence = lines 499/501 (`Band = 1, i=21/22` inside the
  `MMRF_TX_DNL[1, 0][..]` block) — **4G TX DNL**.
- The `Band=1 Start !` / `Band=1 End !` pair = lines 1261/1290 and belongs to
  **3G DNL** (`[3G DNL] Band=1 Start !`), not 4G as first written.
- These remain TX-stage evidence only; the RX event (2..5) execution in #15 stays
  UNCONFIRMED. (A "#19" reference in one summary was a typo for #15; this document
  never contained it.)

### File-read ordering corrected (raw-text verified)
- `r16diag_f17_text.txt` (#17): EL52_001 read at line 35633 (after the 35407-35415
  fatal burst) and at 36095 (after the 35869-35877 burst).
- `r16diag_crash_text.txt` (#16-era crash loop): **EL31_000 @35808 and EL52_001
  @36017 before the fatal burst at 35817-35826; EL31_000 @36259 and EL52_001 @36468
  after the burst at 36268** — the pair is re-read once per boot cycle in the loop.
- These lines record the file opens, not the returned content.

### Complete-pair analysis (this device = the same RF variant; no flash needed)
- **EL31_000[0:300] == RAM RX Event block byte-exact** (like EL52_001 for RX Data) —
  both mappings now source-verified. File sizes: EL31_000 = 302 B (300 + 2-B trailer),
  EL52_001 = 2,402 B (2,400 + 2-B trailer) — consistent with the LID-table sizes.
- The Band-1 event entry in EL31_000 decodes to the u16 group `2, 2, 5, 1, 0x208, 0`
  — **the demanded range 2..5** (the second AI's reading).
- EL52_001 record states: rec2 = POPULATED (14/48), rec3 = POPULATED (24/48),
  **rec4 = ZERO, rec5 = ZERO** (recs 6..8 also zero).

### Verdict data
The event entry demands range 2..5; the data file supplies only records 2..3;
**records 4 and 5 are zero in the calibration file itself**. The pair is internally
inconsistent — the Band-1 RX calibration is partially missing at the source.
Calibration validity: the pair is defective as stored. The healthy same-variant
reference would still show what a complete pair looks like.

### Ordering correction (third round — the real assert line)
- The **real EL1 assert** in `r16diag_crash_text.txt` = **line 36223**:
  `[1] Assert fail: modem/ephy/ephy_rf/ephy_rf_error_check.c 85 0x0 0x1 0x0 - EL1`
  `[1] Expression: Data_Seq_Type` — the assert args (0x0, 0x1, 0x0).
  (This also names the module behind the "ephy" functions: `ephy_rf/ephy_rf_error_check.c`.)
- Both file reads — EL31_000 @35808 and EL52_001 @36017 — are **before** that assert.
  Only EL31_000 precedes the DHL2ELT messages at 35817-35826; those messages are the
  benign Invalid-database-signature class, NOT the assert. The earlier "fatal burst"
  framing was wrong.
- **The same assert is inside the f17 capture** (fourth-round correction):
  `r16diag_f17_text.txt` order = the EL52_001 read @35633 → **the EL1 assert @35837**
  (the identical `ephy_rf_error_check.c 85 / Data_Seq_Type` line) → the EL52_001
  re-read @36095. The earlier claim that the #17 assert precedes that session's
  window was wrong.

### #17 direct cause (second AI's register-level analysis) + the #15 check
- The #17 dump: the Band-1 event **activated**; the executor selector = 1 = the event
  field; the walk selected range 2..5; records 2/3 carry type 2; records 4/5 fully zero;
  **the saved r5 points exactly at the type field of record 4**. Direct cause of the
  #17 assert: walking an active range into a zero-type record
  (`Data_Seq_Type` mismatch at ephy_rf_error_check.c:85).
- Pointer test across dumps: u32 `0xF279A950` (rec4 type field) appears at the file
  offsets `0x258FDD4` and `0x37D532E` in #17 — **one unique saved-frame occurrence,
  not two**: the 128-byte windows around both are identical and the separation
  (0x124555A) equals the dump's duplicated-region spacing. Corrected from the earlier
  "twice" wording. The pointer appears **zero times in #15**. This test is asymmetric
  on its own (a saved r5 only exists inside a crash frame), so absence in #15 is not
  standalone proof.
- The determinism argument, downgraded per review: equality of the two snapshot blocks
  does not determine #15's state at its own walk time. **"The event was not activated"
  is a plausible explanation** (if the same check path had reached record 4 and read
  Data_Seq_Type = 0 at that moment, #15 would have hit the identical assert; it did
  not), but the same-event execution in #15 formally **remains unconfirmed**.

## Fifth round — code-path analysis (EPHY_RF_SetCustomData -> mipi_combine_data)

### Structure (from the archived ELF, md5 a9912e68..., objdump symbols + disassembly)
- `EPHY_RF_SetCustomData` @0x1E8E1C (0x540) — called from **DRV_DSP_Boot_Proc**
  (@0x174F9A, the DSP boot path). Body = a table scan loop (the +26-B entries), a
  24-B memcpy per match, then flag-ORR 0x1000 marks.
- `mipi_combine_data` @0x1EB05C (0x74): entry `subs r0,#1; cmp r0,#4; bhi ->assert-path`;
  a `tbb` switch over the record type 1..5 (five bit-packing combine forms);
  the default path (@0x1EB0B8) loads the args and calls
  **`EPHY_ErrorCheck_Data_Seq_Type` @0x1EC434** (bl @0x1EB0C2).
- `EPHY_ErrorCheck_Data_Seq_Type`: pushes (r0, r1, r2), `adds r1,#1`, then
  `__kal_assert_fail_ext_veneer` with the file string @0x6FC4AF, the expression string
  @0x6FC4BD ("Data_Seq_Type"), line 85 (r2=0x55). The caller passes
  (the found type, the expected = 1, 0) — **the trace args (0x0, 0x1, 0x0) = the found
  record type 0 vs the expected 1**.
- Other ErrorCheck_* siblings: SubFreq_Lower_Bound (:92), Upper_Bound (:99), Zero (:105).
- `EPHY_RF_CheckRFMipiBypassDataTable` (the region near 0x1EC2A0) references the RAM
  globals 0xF2780334 / 0xF2780630 / 0xF279A338 / 0xF2798C08 / 0xF27A5174 / 0xF27A890C.
- mipi_combine_data callers: @0x1EB3B0, @0x1EB670, @0x1EB8E4 (the last inside
  `mipi_imm_bsi_table_post_process.constprop.8` @0x1EB8B8).

### Per-build byte hash of these ranges (the raw bytes = placement/literal noise)
All seven ranges hash differently across r15/v3/v3b/v4 — but the aligned
mnemonic comparison proves this is placement/literal-only:

### Aligned mnemonic comparison (the decisive test)
The per-build assert-call site found by the placement-independent signature
(`9df80c00 bdf80810 2246`): r15 @payload-VA 0x1EB0B8 (= the ELF!), v3 @0x1EB170,
v3b/v4 @0x1EB180. Slices re-aligned to each build's own entry (call VA - 0x5C,
length 0x74) and disassembled:
- r15: `subs r0,#1; push {r4,lr}; mov r4,r1; cmp r0,#4; bhi ->assert; tbb [pc,r0] ...`
- v3: the IDENTICAL mnemonic sequence (only the branch target address differs).
- v3b/v4: the IDENTICAL mnemonic sequence (the same placement, v3b=v4 as expected).
**The assert-path code logic is identical in all four builds.** The per-build byte-hash
differences are placement and literal-pool only. The code is NOT the behavioural
difference; the runtime activation is.

### Per-condition table (the directive's table)
| condition | where (address) | value source | #17 evidence | #15 evidence |
|---|---|---|---|---|
| the event activation / the selector = 1 | the runtime caller of the walk chain (the SetCustomData/DRV_DSP_Boot_Proc context; the exact store site unknown) | runtime | selector = 1 (the dump, the second AI) | UNKNOWN (no marker in the capture; the r5 pointer absent — the asymmetric test) |
| the range 2..5 | the EL31_000 Band-1 entry (the file bytes, the u16 group `2,2,5,1,0x208,0`) | static NVRAM config | confirmed (the walk selected it) | same config loaded (the bit-identical block) |
| the record-4 type = 0 | EL52_001[192+4] (= the RAM 0xF279A950) | static NVRAM config | read as 0 -> the assert (the saved r5 -> 0xF279A950) | present as 0 in the RAM (bit-identical); not walked (no pointer trace) |
| mipi_combine type switch | 0x1EB05C (+0xC4 in v3b/v4) | the code | the same logic | the same logic |
| the ErrorCheck_Data_Seq_Type call | 0x1EB0B8 (+0xB4/+0xC8) | the code | reached | not reached |

### Summary (the directive's closing format)
- **The last verified common point**: the config pair (EL31_000 + the first 432 B of
  EL52_001) bit-identical and present in both runs' RAM; the assert-path code logic
  identical across all four builds; the combine mechanism (the type outside 1..5 ->
  the ErrorCheck_Data_Seq_Type assert, the found 0 vs the expected 1) = the same code
  everywhere.
- **The first provable difference**: the #17 run ACTIVATED the Band-1 event (the
  selector = 1, the walk into range 2..5, the stop at the zero-type record 4, the
  saved r5); the #15 run shows no activation trace and no assert. The activation step
  is the first runtime divergence — its code path is identical, so the difference is
  in the runtime value of the selector, not the logic.
- **The concrete next step**: identify the store site of the selector (the runtime
  caller of the walk chain — the SetCustomData/DRV_DSP_Boot_Proc context) and obtain
  its value in the #15 run (the dump address once the store site is known). That
  single observation decides between "the event was not activated in #15" vs
  "activated but the walk aborted earlier".
- The calibration-validity question still requires the healthy same-variant
  EL31_000/EL52_001 reference pair (the identity + the hashes to be recorded when
  available).

## Sixth round — selector-origin chain + pre-read conditions (the v3b-VA verified)

### The selector chain (verified against the v3b IMG at its own VAs)
All addresses below = the v3b payload VAs (the fresh-link placement; the ELF VAs
differ — the earlier constant-shift assumption is invalid, the mapping is
per-function).
- `mipi_dram_data_composite`: **`movs r3,#1` @0x1EBDC2** → marshals the args →
  **`str r3,[sp,#4]` @0x1EBDCE = the stack arg 6** → `bl 0x1EBA14`
  (= the rx_con_table_post_process step). VERIFIED byte-exact in the v3b IMG.
- The intermediary (the wrapper near 0x1EBA60): full arg-marshalling (the stack
  slots 0/4/8/12/16/20/28), **`str r7,[sp,#12] @0x1EBA96 = the stack arg 8`** →
  `bl 0x1EB29C` (= the evt_data_configure_process step, which reads its own
  [sp+172] per the second AI's frame analysis). VERIFIED.
- The chain search in r15/v3 by the instruction signature: NOT completed (the
  Thumb halfword byte-order invalidated the first two signature attempts; the
  corrected-order search is the remaining mechanical step).

### The pre-read conditions (the v3b caller region 0x1EB360-0x1EB410)
- The **type dispatch**: `cbnz r7,..; cmp r7,#1; cmp r7,#2` — r7 = the
  Data_Seq_Type class; the cases 0/1/2 each select a different source table
  (the literal pools @0x1EB52C/530/534) or fall to the default.
- The **event-field-vs-selector match**: in the case 2 branch,
  `ldr r0,=0x1EB534-target; ldrh r3,[r0]; cmp r3,#1; bne..` — **a halfword global
  compared against 1**: this is the selector check the second AI described
  (the mismatch branches away before any record read).
- The exact jump @0x1EB3EE-0x1EB3F0 = just past this extract; the dispatch and
  the selector-compare above are the conditions that guard the record walk.
- For #15: the corresponding frame values are UNKNOWN — its dump is the 521
  state (the SIM crash), this chain's transient frames are not present there,
  and the trace has no RX-side markers. **Recorded: UNCONFIRMED.**

### Assert-args interpretation corrected
`mipi_combine_data` @0x1EB0B8 re-loads **r0 = ldrb [sp,#12]** and **r1 = ldrh
[sp,#8]** from its caller's stack-passed data before the ErrorCheck call — these
are the caller's marshalled values, NOT "the found type vs the expected 1" as
first written. The reliable witnesses for the Data_Seq_Type=0 in #17 are the
zeroed record 4 itself and the saved r5 pointing at its type field; the exact
meaning of each stack slot needs the caller's frame layout (the remaining work).

### Closing summary
- **The last verified common point**: the selector chain (the movs-1 → the arg6 →
  the rx_con_table post-process → the arg8 → the evt_data_configure_process)
  verified byte-level in v3b; the same chain's code logic was shown identical
  across all four builds in the previous round; the config pair identical in both
  dumps.
- **The first provable difference**: the activation — #17 walked with the selector
  1 into range 2..5 and stopped at the zero-type record 4 (the r5 + the assert);
  #15 has neither the walk trace nor the assert.
- **The most precise data needed next**: the runtime value of the selector (and
  the Band-1 row index) in the #15 run, obtainable either from the #15-side frame
  at the chain entry (if a matching #15-era EE dump with this transient frame
  existed — none does) or from instrumenting the chain entry (the next flash,
  requiring its own approval). Secondary: the global targeted by the literal at
  v3b 0x1EB534 (the selector-storage address).

### Seventh round — chain verified in all builds + the pre-read condition map
- **The selector=1 transfer chain verified in r15, v3 AND v3b** (the corrected-order
  instruction signature, one hit per build): r15 @payload-VA 0x1EBCFA, v3 @0x1EBDB2,
  v3b @0x1EBDC2. Both BL destinations resolve to the corresponding functions in every
  build (the second AI's verification independently reproduced).
- **The event-selector compare (v3b @0x1EB2E2..0x1EB2EC) decoded:**
  `ldr r4,[sp,#160]` (the row pointer) → `ldrh r3,[r4,#6]` (the event field) →
  `cmp r3,#0; beq 0x1EB4FE` (a zero event field skips the row) →
  `ldr r5,[sp,#172]` (the selector) → `cmp r3,r5; bne 0x1EB4DC` (the mismatch skips).
- **The literal @0x1EB534 = 0xF2780334 = `LTE_MIPI_BYPASS_FEATURE_ENABLE`**, used in the
  mode-2 branch (`ldrh r3,[0xF2780334]; cmp r3,#1`) — i.e. that compare is the bypass
  feature gate, not the selector (the earlier "selector halfword==1" wording corrected).
- **The jump @0x1EB3EE-0x1EB3F0 decoded:** `ldr r1,[sp,#76]` (the row index) →
  `add r3,sp,#120` (the row table) → `ldrh r4,[r3,#-28]` (the row's class field) →
  `cmp r4,#0; beq 0x1EB4B0` — **a zero class field branches to the combine-default
  path**, which hands the zero-type record to `mipi_combine_data` and reaches the
  assert. The 0x1EB3C0/0x1EB3D0 blocks marshal the assert args for the sibling error
  classes (lines 483/486).
- **The #17 frame values recorded separately:** [sp+180] = 0 and [sp+172] = 1 (the
  selector slot), per the second AI's frame analysis.
- **The bypass gate is identical in both dumps:** `0xF2780334` = 1 in #15 and #17.

### Distinguishing-power assessment
The selector is a compile-time constant 1 (identical in all builds) and the bypass gate
is 1 in both dumps — **no existing artifact can distinguish "a different row selected"
from "the pre-read condition not passed" in #15**: the transient frames are absent from
its dump, the trace has no RX markers, and every static input is identical. The
distinguishing observation requires instrumenting the chain entry (a new flash,
needing separate approval) or a healthy same-variant reference pair to reinterpret the
assert as a data defect rather than an activation defect. Until then the same-event
execution in #15 stays **UNCONFIRMED**, with "not activated" as the leading plausible
explanation.

### Eighth round — the mode-0 table state: the distinguishing observation found
- Correction recorded: the `beq 0x1EB4B0` @v3b 0x1EB3F0 (and v3's 0x1EB3E0→0x1EB4A0)
  is the **record-skip path** — it advances the record pointer by 48 B and the counter
  by 1; a zero halfword means "skip the current record", not "fail".
- **The mode-0 table at 0xF31E016C read with each dump's verified mapping:**
  - #17: POPULATED — `u16[0..4] = 0x526C, 0x5302, 0x5398, 0x542E, 0x54C4`, count 0x5
    at index 10; the local [SP+92+2×index] = 0x526C matches the table halfword
    (the second AI's verification reproduced).
  - **#15: ALL ZEROS — the table was never built in that run.**
- Snapshot vs execution: the table state is the crash-time snapshot; since this table
  is the OUTPUT of the selector chain (built pre-SIM — it is populated in the #17 dump
  which crashed before SIM), its emptiness in the #15 dump means **the chain never
  executed in the #15 boot** (a built-then-cleared sequence has no known mechanism).
  The definitive part = the snapshot difference itself; the inferred part = the
  non-execution.
- **Answer to the distinguishing question: YES, the data now distinguishes.** It is
  neither "a different event/row was selected" nor "the same row was selected and the
  record-read condition passed" — **the selector chain never ran in #15**: no table,
  no row selection, hence no record-4 read and no assert. In #17 the same row (Band-1,
  index 0, halfword 0x526C) was selected, the record-read condition passed (0x526C ≠ 0),
  the walk reached the zero-type record 4, and asserted.
- The remaining formal caveat: this rests on the table being persistent from build-time
  to dump-time within a run (supported by #17's pre-SIM crash preserving it; no clearing
  mechanism is known in the analyzed code).

### Ninth round — result corrected + the chain-entry gate checked
- **Result framing corrected:** not "the chain never executed" but the evidence-exact
  statement: **"the mode-0 table at 0xF31E016C is zero in the #15 snapshot."**
- **`LTE_MIPI_ENABLE` @0xF278033A read with each dump's verified mapping:**
  **= 1 in BOTH #15 and #17** (bytes identical: `1a00 0100 0100 0500`). This is the
  gate checked before `mipi_subfreq_pre_scan` and `mipi_dram_data_composite`.
- Consequence: the chain-entry gate was OPEN in both runs, the gate code and the
  selector constant are identical, and the config is identical — yet the mode-0 table
  is zero in #15 and populated in #17. **The remaining unknown has moved upstream of
  `mipi_dram_data_composite`**: whichever caller/gate decides whether the composite
  (and the table build) runs at all.
- Witness-type disclosure: every #15-side datum here is a **snapshot** witness
  (crash-time state). No execution-moment witness exists for #15 in this chain (no
  frame, no trace marker). The #17-side r5/[sp+172] witnesses are execution-moment
  (the assert frame).
- Formal state of the same-event execution in #15: **UNCONFIRMED** — narrowed to
  "the composite/table-build stage did not run (or its output was not persisted),
  with an open upstream gate above `mipi_dram_data_composite`."

### Tenth round — registration stage checked (the branch resolution)
- The ELF symbols: `EphyRFDramAddr` @0xF31A10E4 (.bss), `rfDramStartAddr` @0xF31C6C00 (.bss).
- **Read with the #15 dump's verified mapping: BOTH = 0x00EA0200** — the registration
  stage (up to `rfDramStartAddr`) COMPLETED in the #15 run. Per the agreed branching,
  priority moves to the `mipi_subfreq_pre_scan` entry/exit and the mode-0 table
  persistence — and the persistence is already answered: the mode-0 table is zero in
  the #15 snapshot while populated in #17.
- **Convergent divergence point: between the rfDramStartAddr registration (completed,
  snapshot witness 0x00EA0200) and the mode-0 table build (absent, snapshot witness
  all-zero) — i.e. the `mipi_subfreq_pre_scan` stage.**
- The #17-side .bss placement: the ELF-symbol VAs read shifted data in the #17 dump
  (EphyRFDramAddr = 0x2AF40001, rfDramStartAddr = 0) — the fresh-link .bss moved; the
  value 0x00EA0200 does appear in the #17 dump but not at the symbol VAs. The #17
  registration is evidenced by the second AI's frame analysis; locating the #17 .bss
  exactly is the remaining mechanical step for a symmetric cross-read.
- **`LTE_MIPI_ENABLE = 1` is recorded as the dump-time status of both runs** (identical
  bytes) — not a run differentiator.

### Eleventh round — .bss placement correction: both runs registered
- The second AI's +0x180 hint confirmed: **the #17 (v3b/v4 fresh-link) .bss is shifted
  +0x180** vs the ELF symbol VAs. Corrected reads:
  - #17 @0xF31A1264: EphyRFDramAddr = **0x00EA0200**; @0xF31C6D80: rfDramStartAddr =
    **0x00EA0200** — both registered ✓.
  - #15 @the ELF VAs (0xF31A10E4 / 0xF31C6C00): both = **0x00EA0200** — registered ✓
    (the v3 build keeps the ELF .bss placement).
  - The earlier "#17: rfDramStartAddr = 0" was the misaligned read; retracted.
- **Resolution: the registration stage completed in BOTH runs** (each at its own .bss
  placement, snapshot witnesses). Per the agreed rule, the snapshot evidence now
  **justifies focusing the investigation on the `mipi_subfreq_pre_scan` entry/exit and
  the mode-0 table persistence** — the divergence point stands: registration done,
  table built in #17 / zero in #15.
- A direct function-pointer identity check for f15_ref.bin (the chain-entry VAs per
  placement) returned zero hits in both dumps — such pointers are not stored in RAM;
  the f15_ref identity rests on provenance (the flash-#15 session) + the ELF-VA .bss
  match (the v3 placement).

### Twelfth round — contested evidence, recorded honestly
- The second AI reports that in the v3 IMG the SetCustomData/setRFMipiDataTable write
  destinations are the SHIFTED addresses (0xF31A1264 / 0xF31C6D80), same as v3b.
- My attempt to locate the v3 SetCustomData by its r15 entry signature failed (zero
  hits) — the fresh-link compilation uses a different instruction sequence, so I could
  not independently read the v3 literals at +0xFC / +0x268 / +0x26C and the second
  AI's write-destination claim is UNVERIFIED by me.
- Meanwhile the f15 dump reads 0x00EA0200 at BOTH ELF-symbol VAs (the sane registration
  values), which contradicts a shifted .bss in the v3 build.
- The two readings cannot both describe the same layout; the resolution needs either
  the second AI's v3 write-instruction dump (addresses + bytes) or the fresh-link map
  file for the v3 build (not retained by me).
- UNAFFECTED by this dispute: the mode-0 table at 0xF31E016C is all-zero in the #15
  dump and populated in the #17 dump (each read with its own verified mapping), and
  the assert-path logic is identical across builds. The same-event execution in #15
  remains **UNCONFIRMED**.

### Thirteenth round — MAJOR provenance correction (the second AI's IMG reading confirmed)
- **All three IMG readings independently reproduced byte-exactly:** v3 @IMG 0x1E9010 =
  0xF31A1264, @0x1EC258 = 0xF31C6D80, @0x1EC25C = 0xF31E016C. The signature search per
  build: r15 @IMG 0x1E8E5C (the literal **0xF31A10E4**), v3 @0x1E8F14, v3b/v4 @0x1E8F24
  (the literal **0xF31A1264**).
- **Consequence: the v3 build (#15) writes the SHIFTED addresses** (0xF31A1264 /
  0xF31C6D80 / 0xF31E016C) — the second AI was right; my "v3 keeps the ELF .bss
  placement" is retracted.
- **Consequence for f15_ref.bin:** its SetCustomData literal = 0xF31A10E4 = the
  **r15 layout** → f15_ref is a dump of an r15-layout build, **not the v3 (#15) build**.
  The session MDLog1_2026_1213_221958 therefore predates flash #15, and the trace
  r16d_a.muxraw from that session is the **r15-build's trace**, not the v3's. All
  statements in earlier rounds attributing 86 CMDs / the 521 / the DNL counts to
  "#15" actually describe the **r15 build**; the v3 build's runtime state has never
  been dumped.
- Corrected registration picture: the **r15 build registered both variables**
  (0x00EA0200 at the ELF VAs — the round-11 read was the r15 build, correctly
  addressed); the **#17 build registered both** (0x00EA0200 at the +0x180 VAs). The
  v3 build's registration = unmeasured.
- The mode-0 table finding likewise re-attributed: **zero in the r15-build dump,
  populated in the #17-build dump.** The assert/activation analysis of #17 is
  unaffected. The same-event execution in the v3 (#15) build remains **UNMEASURED**.

### Fourteenth round — the 3-hour offline mission (phases 1–5, read-only)

**Phase 1 — file/run identity (COMPLETE).**
Device dump inventory (all full-size EE dumps):
| dump | size | session | build (ROM-verified) |
|---|---|---|---|
| MDLog1_2026_1213_211030/211300.bin | 94,226,959 | Dec 13 21:1x | r15-family |
| MDLog1_2026_1213_221938.bin (= f15_ref) | 94,226,959 | Dec 13 22:21 | **r15** (the second AI's ROM match; all 7,669,528 ROM bytes = the r15 IMG) |
| MDLog1_2026_1213_013124/013630.bin | 93.8 MB | Dec 13 01:3x | r14-era |
| MDLog1_2026_1214_011203.bin (= f17_ee_big) | 92,842,262 | Dec 14 01:12 | **#17 (v4)** — the +0x130 mapping, the shifted .bss, the populated mode-0 table |
| 011220/011237/011254/011405/011422/011641/011659/011756/011813/012054 | 92.5–94.2 MB | Dec 14 01:1x–01:22 | **#17-era** (the crash-loop sessions) |
| MDLog1_2026_1214_024649.bin | 94,226,959 | Dec 14 02:48 | r15-family (the post-restore) |
| The #16-era sessions (0039xx–0101xx) | only 8.7 MB partials | — | no full dump |
**Result: NO artifact with the v3 (flash-#15, md5 5ab31b75…) ROM exists in the
accessible set. The v3 build's runtime state = UNMEASURED — there is nothing to
correct: no conclusion was ever drawn from a real v3 dump.**
- **r16d_a.muxraw attribution: RESOLVED = the r15-build trace.** Its session
  (MDLog1_2026_1213_221958) contains 221938.bin whose ROM = r15 (the verified
  base 0x13B71FC, the literal 0xF31A10E4). One session = one build. The earlier
  "r16d_a = the #15 capture" attribution is RETRACTED; the 86-CMD/521/DNL data =
  the r15 build. The v3's DIAG silence = therefore never observed either (the
  uncovered-returns analysis stands as the source-level explanation only).

**Phase 2 — the RF path difference (the table; the witness types marked).**
| item | r15 build | #17 build | witness type |
|---|---|---|---|
| LTE_MIPI_ENABLE @0xF278033A | 1 | 1 | snapshot, both |
| EphyRFDramAddr | 0x00EA0200 @0xF31A10E4 | 0x00EA0200 @0xF31A1264 (+0x180 placement) | snapshot, both |
| rfDramStartAddr | 0x00EA0200 @0xF31C6C00 | 0x00EA0200 @0xF31C6D80 | snapshot, both |
| mode-0 table | POPULATED @0xF31DFFEC (300 B = identical to #17's) | POPULATED @0xF31E016C | snapshot, both |
| selector | constant 1 in the code | constant 1 + [sp+172]=1 | code (both) + the #17 frame |
| event range 2..5 | in EL31_000 (the identical config) | same + the walk executed | snapshot + the #17 frame |
| the record-4 walk | no execution-moment witness | r5 → the rec4 type field; the assert | the #17 frame only |
- The path addresses per build = matched via the placement-independent signatures;
  the logic = identical (the round-5 mnemonics). **The v3 build = UNMEASURED (no dump).**

**Phase 3 — the calibration pair (COMPLETE, the verdict = the data defect).**
EL31_000 (300+2 B, the LID 0x119) and EL52_001 (2,400+2 B, the LID 0x151): the
Band-1 event row demands 2..5; EL52_001 records 2–3 populated, **4–5 zero on disk**;
the RAM copies faithful. The direct assert cause = clear (the walk into the zero-type
record). What is still missing for the between-build explanation = the runtime
selector/activation state of the r15 build (no artifact). A healthy same-variant
reference pair is still required for the calibration-validity verdict — not present
in the accessible files (this device = the same DB everywhere).

**Phase 4 — the main SIM issue (the re-attribution).**
The b0 87 00 09 divergence analysis (the first 42 APDUs identical; the divergence
at the EF_IMSI read; r15 skipping b0 86/b0 92 and re-selecting) belongs to the
**r15-build trace (r16d_a)** — now correctly attributed. The evidence distinguishes
as far as: the response data after b0 87 00 09 = corrupted or invalid in a way that
makes the driver skip b0 86/b0 92 and re-select — receive-corruption vs the driver's
post-receive decision remains undistinguished without the response-byte metadata
(the DIAG instrument never emitted; the raw-payload logging needs the dummy-USIM run
per the campaign law). The DIAG silence cause = left open (the trace = not
DIAG-attributable).

**Phase 5 — the closing summary.**
- **The last verified common point:** the calibration pair (EL31_000 + the first
  432 B of EL52_001) bit-identical in both dumps; the mode-0 tables populated and
  mutually identical (at each build's own placement); the registration completed in
  both; the assert-path logic identical across all four builds.
- **The first provable difference:** only the #17 run activated the Band-1 RX event
  and walked range 2..5 into the zero-type record 4 (the r5 witness + the assert at
  ephy_rf_error_check.c:85). The r15 build shows no walk witness; whether it
  activated the event = UNCONFIRMED (no execution-moment artifact).
- **The concrete next step:** obtain a runtime witness for the r15-build (or any
  non-#17 build) at the walk-chain entry — either instrument the chain entry
  (a new flash, needing the user's separate approval) or capture a full EE dump
  during an RX-active window on a build whose ROM identity is registered first.
  For the calibration verdict: pull the healthy same-variant pair from a working
  device (the user action).

### The appendix — the changed previous results (the provenance correction)
1. "r16d_a = the #15 capture" → RETRACTED: it is the r15-build trace (the session's
   ROM = r15-verified).
2. "86 CMDs / the 521 / the DNL counts of #15" → re-attributed to the **r15 build**.
3. "the #15 build registered at the ELF VAs" → re-attributed to the r15 build; the
   #17 registered at +0x180.
4. "the mode-0 table zero in #15" → re-attributed: zero was read at the #17's
   address in the r15 dump; at the r15's own address (0xF31DFFEC) the table is
   POPULATED. The table state is NOT a between-build difference.
5. "the chain never executed in #15" → corrected to the snapshot-exact statement and
   now superseded by the round-8-13 chain (the table built in both; the walk = the
   open question).
6. The DIAG silence = never observed on the v3 build (no v3 trace exists); it was
   the r15 build's silence (no DIAG code at all). The source-level uncovered-returns
   explanation for the v3 stands untested.
7. The f15_ref.bin identity = the r15-build runtime reference (NOT the v3/#15
   reference) — the name "f15_ref" is misleading; retained for continuity.

### The key artifact hashes
- f15_ref.bin (221938.bin): the r15-build runtime reference — the ROM = r15 (the
  second AI's verification), the base = 0x13B71FC.
- f17_ee_big.bin (011203.bin): the #17 runtime — the base = 0x13B732C (+0x130).
- EL31_000: 302 B; EL52_001: 2,402 B, md5 `26a65219c27ea93405904715aa91ee1e`.
- The v3 flash IMG: md5 `5ab31b754d63c1d0d1eaa630995e7afe` — no runtime dump matches
  its ROM in the accessible set.

### Decisions reserved for the user's return
1. Approve/reject instrumenting the walk-chain entry (the flash) to obtain the
   selector/row-index witnesses on a non-#17 build.
2. Provide or arrange the healthy same-variant EL31_000/EL52_001 reference pair.
3. The GitHub token for the pending push (the evidence chain 7827435…a5a1016 +
   418a786/88c3ee1/e65fe65/4e7d396/4bf5759/f16abc1/9896c3f + this commit).

## Session events this thread (flashes #16/#17, DIAG absence)
- r16-diag v3b (extra coverage: SIM_DIAG_DUMP on the two uncovered returns in SIM_CMD
  (@3301 `#ifdef NoT0CTRL` guard and @4069 `is_err` exit), `sim_last_int_g` recorded in
  the interface-0 HISR, `lint=` field added) built clean, flashed #16:
  readback-verified twice (md5 `521fdf23...`).
- Both #16 and #17 (v4-clean, md5 `b61abd67...`) **crash-looped pre-SIM**:
  ~17-18 s/session rotation, zero reset-OK/CMD/DIAG lines; boot phases degraded
  (`md1:3/2/3` -> `1/0/3`). Flash #15's v3 build booted normally (`4/2/2 -> 4/2/3`),
  so the v3b-only changes (global + HISR store + lint format + @4069 dump) are
  implicated, not the syscomp byte (v3 carried it too and booted).
- Syscomp forensic note: trial.syscomp.obj offset 0x185c-d maps to payload 0x6D0551
  (the second stack-field copy), NOT Codex's 0x6D0491; a mispatch there was reverted;
  trial state restored to `e0 0f` (= 4,048 stored = 4,032 alloc). The 4,800-byte r15
  parity is NOT reachable via syscomp — the stack fields at payload 0x6D0491/0x6D0551
  live in the mtk_rel binary region (pcpc.obj/ul1_hs_plus per the link map).
- Phone restored to r15 (md5 `b7c813b3...`), full-file readback verified, boots
  `md1:4/3/3`, SIM NOT_READY (the known r15 stable state).

## Next steps for the second AI
1. Re-bisect v3b pieces (the HISR store vs the @4069 dump vs the global) if the DIAG
   instrument is still wanted; alternatively give up in-firmware instrumentation for
   now and correlate from dumps (this report's method).
2. If the SFI-7 response question is still open, the r16d_a muxraw remains the only
   capture of the exchanges; the DIAG instrument never emitted (returns via the
   uncovered paths) — see the trace-align doc section on the covered/uncovered returns.
3. AllMap/AllFile = AP-domain; the md-internal LID 0x119/0x151 -> file mapping is
   inside the modem binary (not extracted). Structural matching (this report) is the
   practical verification path.
