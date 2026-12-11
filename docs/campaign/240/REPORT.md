# REPORT — phase-324-feeder-fix-r240 (FIX-1 feeder repair + r240 BUILD)

Claimed 2026-11-09 19:5x (CLAIMED_phase324.txt first). Dispatch: INBOX TOP
2026-11-09 19:4x [HERMES -> opencode], phase-324-feeder-fix-r240 BUILD DISPATCH.
Folder law: ONE folder D:/htc-modem/phase-324-feeder-fix-r240/ + build round
folder D:/htc-modem/modem-ver-240/. ZERO device contact this phase (no adb, no
flash, no reboot — Hermes flashes r240 after independent verification). Every
claim cites a file in logs/ of this folder.

## 0. Executive answer

FIX-1 feeder repair is INSTALLED and GATED: the compile-time CACHED_EXTSRAM
PROGBITS tables in custom/modem/el1_rf/MT6795_LTE_MT6169_CUSTOM/lte_custom_mipi.c
were repaired from byte-copy historical sources (prehtc / r179pre / vendor
templates), the phase-323 census re-run on the INSTALLED TREE shows **ZERO
walked-range violations** (T1 GATE, logs/22), and r240 was built with the
r238/r239 recipe and delivered to modem-ver-240/ with the full 24 B family-gate
patch re-applied (9 sites phase-322 + nop135 phase-320). Two MATERIAL findings
beyond the dispatch card, both evidence-backed:
(a) the repaired EVENT tables REQUIRED `LTE_MIPI_EVENT_NULL` stop rows — the
    walk's outer loop terminates only on `evt==0` (decode logs/03) and the
    binary layout puts NON-event content after each repaired table (logs/05),
    so a bare trim would have left live overrun paths (e.g. Band8_RX_EVENT
    overrunning into Band17's repaired `{8,9}`);
(b) the PAIRED BPLGU DB is NOT 4ea3c50f: the DB is compile-time-coupled to the
    feeder (NVRAM record content) — the r240 build produces **fb94cf1e**
    (7930734 B, +26 B vs 4ea3c50f). r240 MUST be flashed paired with fb94cf1e.
    (The INBOX expectation "expected unchanged 4ea3c50f — confirm from the
    tree" was confirmed FALSE by the tree: r236–r239 DBs were identical only
    because the tree was unchanged across those bytes-only rounds.)

## 1. T1 — FIX-1 edits (server tree, .orig-324 backup law)

File: custom/modem/el1_rf/MT6795_LTE_MT6169_CUSTOM/lte_custom_mipi.c.
Pre-edit state verified = phase-323 byte copy `lte_custom_mipi_current.c`
(md5 19f20f69f842fc838aa12c1de9414258, logs/ssh_01 probe). Backup
`lte_custom_mipi.c.orig-324` created BEFORE any edit (md5 == pre-edit, server
log 18/21). Edit script scripts/07_edit_feeder.py (byte-transparent latin-1
round-trip); edits applied bottom-up with per-span exact-once guards:

| # | table | change | byte-copy source |
|---|---|---|---|
| E1 | LTE_Band5_MIPI_TX_DATA | 13-row garbage body (12 rows elm=18876/8490 + NULL@12) -> clean 9-row body (PA×6, ASM×2, NULL@8) | prehtc whole-body byte copy (logs/06) |
| E2 | LTE_Band5_MIPI_TX_EVENT | 4 illegal rows -> stock template PA{0,4} ON US2OFFCNT(12), PA{5,5} OFF US2OFFCNT(20), ASM{6,7} ON US2OFFCNT(11) + EVENT_NULL stop | template rows 0-2 = origs3 LTE_Band1_MIPI_TX_EVENT (logs/01); stop-row form = current Band38_RX_EVENT |
| E3 | LTE_Band17_MIPI_RX_DATA | rows 4-5 (two r211a NULLs) -> r179pre rows 4-10 (6× ASM {7340..7460,0x1C,0xB8} incl. the r179-era `/* NULL->VALID */` row + trailing NULL) | r179pre (logs/06); NULL row normalized to the file-standard {0,0,0} triple form (byte-identical zeros, removes gcc scalar-braces warnings) |
| E4 | LTE_Band17_MIPI_RX_EVENT | ANT{8,11} -> {8,9} + EVENT_NULL stop | INBOX T1c |
| E5-E7 | LTE_Band3/5/8_MIPI_RX_EVENT | ANT{8,11} -> {8,8} + EVENT_NULL stop | INBOX T1d |

Per-row decision citations (INBOX: "decide per row from r179_pre/prehtc
evidence"): Band3/5/8_RX rows 9-11 DO NOT EXIST in any historical state —
as-received Band3/5/8_RX_DATA = 9 rows (pop 8, no NULL; phase-323 census),
prehtc = 5-row ASM×4+NULL, r179pre = TABLE ABSENT (script 16/17 of phase-323;
re-verified logs/01) — so reconstruction would be INVENTED RF programming data;
TRIM {8,11}->{8,8} keeps every real row (0-8 incl. ANT@8, which the vendor's own
RX template Band1/BandNone_MIPI_RX_EVENT also ends at ANT{8,8} TRX_OFF, current
file lines 82-98) and is the only evidence-grounded choice. Band17_RX rows 4-9
DO have a byte-copy source (r179pre 11-row body) → restore per INBOX.
Declared residual (disclosed): rows 9-11 ANT off-sequence of Band3/5/8 RX are
not programmed (they never existed in this tree); B5 TX ANT-stage rows remain
absent in the vendor-clean body (vendor table was never complete).

Build incidents (disclosed): first edit build FAILED at
lte_custom_mipi.c:274 (`expected '}' before '{'`) — v1 splice joined r179 rows
without separator commas and left a dangling `, // S3 terminator` line
(logs/13/14); fixed in v2 (commas + consumed comment), NULL row normalized in
v3. The error gate refused to package the broken build as designed (logs/12).
A direct server-side gcc syntax/object check with the EXACT build command was
added before each rebuild: v2 PASS-with-warnings, **v3 PASS exit 0 zero
warnings** (logs/18, 21).

## 2. T1 GATE — census on the INSTALLED tree = ZERO violations

Installed tree md5 a70eb62e8fc7536938a3c9782e578d56 (server + fetched copy,
logs/21/22). Phase-323 census script (scripts/14_alignment_census.py) re-run
against the fetched tree copy: **96 EVENT / 64 DATA tables, 0 range violations,
0 garbage-elm rows** (logs/22; cross-checked with scripts/08 on the staging
copy, logs/20). Reference states: current-as-of-r239 = 9 violations,
as-received = 13, r179_pre = 0 (phase-323 logs/14).

## 3. New finding — EVENT-table terminators are REQUIRED (evidence)

The dispatch card listed trims only; the walk decode (scripts/03 on r239.elf)
shows the outer loop reads 12-byte EVENT rows, exits on row word3 (`evt`, +6)
== 0 and is bounded by 25 rows (VA 0x1eb21a-0x1eb21e, 0x1eb428-0x1eb432,
logs/03). The BINARY layout is NOT declaration order (symtab adjacency, logs/05):
the repaired tables' binary successors are non-EVENT content:
- Band5_RX_EVENT -> LTE_Band1_TX_EVENT (2 rows, no terminator — overrun rows
  {6,7}/{8,11} vs band5 pop_upto=8 would re-trip :387 on band5 row9 NULL);
- Band3_RX_EVENT -> LTE_Band38_MIPI_TX_DATA (DATA bytes as fake event rows);
- Band17_RX_EVENT -> LTE_Band38_MIPI_BYPASS_TX_DATA_Set1 (same class);
- Band8_RX_EVENT -> BYPASS_TPC_EVENT_SIZE_TABLE_Set0 (same class);
- Band5_TX_EVENT -> BYPASS_PA_TPC_SECTION_DATA_SIZE_Set0 (same class).
Therefore every repaired table got its own EVENT_NULL stop row (evidence:
vendor's own Band7_RX_EVENT / Band38_RX_EVENT / Band41_TX_EVENT single-NULL
stop form). Census-legal (EVENT_NULL rows are skipped by the census violation
check). The 37 non-repaired EVENT tables still without terminators are
UNCHANGED from r239 — pre-existing vendor-latent behavior, disclosed residual
(G4.3), unchanged by this fix and outside the phase-323 census scope.

## 4. T2 — r240 BUILD (r238/r239 recipe)

Pipeline = proven phase-316/309 law (scripts/build_r240.sh, delivered in
modem-ver-240/): HIAU-shell flavor (make.ini as-found 861277b6 verified),
PERL5LIB fix, `perl make.sh c` clean + `perl make.sh new` FULL build, zero
non-benign error gate + Done. marker + HIAU/LCSH flavor guards (logs/24 STEP 3),
pack hdr64+payload+tail236 from boot-proven donor r211k 8cc96e41
(scripts/r240_pack.py). Tree state pre-build: mipi a70eb62e (FIX-1), thunk
2f4fb1ea (r236 ctx-gate), nvram 86dd8800, no other build running (logs/24).

Fresh-build md5s (server == local 4/4 MATCH, logs/24 STEP 7): MDBIN
bec7ade09a4acece7521a019321553d1 / ELF 6c906dafb2026c7b314ef19da3b35c99 /
DB fb94cf1e6a8802ebad848dcab016ac2a / img f3485c353a5a92cc9382434fd98e033e.
Payload grew +96 B (9001100 vs r239 9001004) = CACHED_EXTSRAM section +0x60
(logs/25: Band17_RX_DATA 0x120->0x210, Band5_TX_DATA 0x270->0x1b0, RX events
0x18->0x24; .bss/NVRAM_LTABLE relocated +96; ELF size unchanged 14814272).

**PAIRED DB DECLARATION**: fb94cf1e6a8802ebad848dcab016ac2a (7930734 B). NOT
4ea3c50f. The +26 B DB delta (5829766 differing bytes in the common region =
compressed/serialized stream shift after a small record change at 0x1fa358+;
first diff byte 0x0c: 0x40->0x5a) is compile-time-coupled to the feeder edit
(NVRAM mirror records derived from the mipi tables, phase-323 §2.1). DB build
is deterministic (r236-239 DBs byte-identical across unchanged-tree rounds), so
this change is content-driven, not noise. Hermes MUST flash img + DB as a pair.

### Family-gate patch re-application (24 B total, 10 sites × 3 layers)

All 20 code symbols verified at IDENTICAL addresses in the fresh ELF (20/20, 0
moved — logs/25) before patching. Applied at ELF=VA+0x8000, payload=VA,
img=VA+0x40 with strict pre-byte guards + readback, 27/27 OK (logs/26):
8 wrapper heads `07b5->7047` (0x1ec434/54/74/94/b4/d4, 0x1ec510, 0x1ec5c8) +
shared blx `0ff228ec->00bf00bf` @0x1eb316 (phase-322 set).
**nop135 (phase-320) was caught MISSING by my own G3 gate** (first gate run
showed ROM diff 00bf00bf vs 01f084f8 at VA 0x1eb424 — logs/28) and applied as
addendum to all three layers + the twin (4/4 OK, logs/31). Final r240 patch
delta vs pristine build = 24 B in 10 windows (checker [7]: elf/payload diffs =
exactly 24 byte positions; img payload region == payload mdbin).

## 5. T3 — GATES

**G3 (ELF diff vs r239.elf d5a5e9eb..., semantic, scripts/17, logs/34):**
every differing aligned word in every PROGBITS section is classified:
RELOC=33575 (address constants relocated to the same symbol's new address,
incl. pointer arrays and code literal pools), RELOC-BSS=2722 (.bss references
shifted by the exact +96 base delta), RELOC-IMM=16 (MOVW/MOVT instruction
immediates carrying the same relocations), SIZETB=12 (per-band row-count /
pointer tables that follow the repair by design), REPAIR=166 (bytes inside the
7 repaired tables), BMETA=2 (build timestamp string), DELTA96=65 (region
end/size constants shifted by +96). **UNCLASSIFIED=0.** Code symbols keep
identical address+size (0 changed); spot-checked functions byte-equal or
relocation-only: the walk (3 reloc pool words), ephy_rf_setRFMipiDataTable (15),
EPHY_RF_SetCustomData (7), both ErrorCheck wrappers byte-equal, both assert
reporters byte-equal — ZERO semantic code deltas. Disclosed: CACHED_EXTSRAM
+96 B, downstream sections relocated, DWARF metadata updated (246+36 bytes).

**G4 (binary walk gate on r240.elf, scripts/17, logs/34):**
- G4.1 the three pointer arrays re-parsed: LTE_MIPI_BYPASS_TX_DATA_TABLE
  0xF279819C->0xF27982B0 (Band38/40/41 BYPASS arrays: word0 [3,3,3,3,0,0]),
  LTE_MIPI_TX_DATA_TABLE 0xF27949E4->0xF27949F0 (14 bands + NULL slots, all
  word0 in {1,2,3} ending 0), LTE_MIPI_RX_DATA_TABLE 0xF27932CC->0xF27932CC
  (Band1/3/17/39/8/5 RX arrays all legal; **Band17_RX = 11 rows [1×10, 0]**,
  **Band5_TX = 9 rows [3×6, 1×2, 0]**) — zero word0 outside {1..5}, zero
  garbage headers: PASS.
- G4.2 EVENT-referenced ranges (bounded by declared table size): 67 checked,
  **0 violations**: PASS.
- G4.3 terminator-missing EVENT tables: 37 of 74 — ALL pre-existing
  (r239-identical, disclosed residual); all 5 REPAIRED tables carry
  EVENT_NULL terminators (binary content printed: Band17_RX_EVENT
  [(1,6,7,1),(2,8,9,1),(0,0,0,0)]; Band3/5/8 [(1,6,7,1),(2,8,8,1),(0,0,0,0)];
  Band5_TX_EVENT [(3,0,4,1),(3,5,5,2),(1,6,7,1),(0,0,0,0)]).
- G4.4 garbage-header rows across 46 DATA arrays: 0: PASS.

**CHECKER-LAW**: offline_check_phase324.py re-run AFTER all writes =
**31 PASS / 0 FAIL** (logs/offline_check_phase324.out.txt). Covers: fresh-hash
of every frozen deliverable, 10/10 patch sites × 3 layers, img-twin equality +
divergence from r239 35ed72bf, DB pairing declaration, frozen-tree census
re-parse (0 violations / 0 garbage), G3/G4 log consistency, 24 B patch-delta
proof, provenance chain, zero-device-contact and folder laws, r239 reference
untouched.

## 6. Deliverables (modem-ver-240/, frozen in logs/00_md5s.txt)

| file | md5 | role |
|---|---|---|
| modem_1_lwg_n.img | 7fe69edbe9c06af5ac7d7813aca1460a | **FLASH TARGET (on-/system filename twin)** |
| r240.img | 7fe69edbe9c06af5ac7d7813aca1460a | byte-identical build twin |
| r240.elf | f8dd423f81a1396b801893b101b8998e | analysis twin |
| r240.payload.mdbin | 5b9fda51a4fc80cdab95edae0b5f9adc | payload support artifact |
| BPLGU...V24.r240 | **fb94cf1e6a8802ebad848dcab016ac2a** | **PAIRED DB — mandatory pair with the img** |
| build_r240.sh / r240_pack.py | 67cf0cb6... / a6dcfb54... | make script + packer (recipe provenance) |
| r240_prepatch.elf / .payload.mdbin | 6c906daf... / bec7ade0... | pre-patch provenance |

Tree deliverable: lte_custom_mipi.c a70eb62e8fc7536938a3c9782e578d56 with
.orig-324 backup (19f20f69...) on the server; tree otherwise untouched, zero
deletions/resets.

## 7. Expected soak signature (Hermes) + verdict classes

FIX-1 removes the root cause: every walked row is whitelist-legal (elm in
{1..5}), every EVENT range ≤ populated rows, all repaired tables self-terminate.
Predicted: ZERO assert frames of ANY family (mml1_rf_mipi.c, ephy_rf_error_check.c,
ephy_mipi_data.c), ZERO CCCI1-DUMP, md_s=1 stable through the 70-430 s CCCI-onset
window + margin to 600 s; then per phase-315/317 lineage the SIM fronts stand
alone: SIM state machine advances -> ICC/IMSI served -> RILD init completes ->
gsm.version.baseband populates -> gsm.sim.state READY (campaign goal).
- (i) loop gone + SIM READY + CSQ>0/reg 43211 = **CAMPAIGN COMPLETE**.
- (ii) loop gone + SIM NOT_READY = fronts standalone (315/317 lineage front).
- (iii) ANY new assert frame (any file/line) = **STOP CLASS** (rule stands).
Rollback anchors unchanged (r238 on-/system 1a3adf30 + 4ea3c50f re-verified
post-boot; r234 03e1ce4a+1f9b972d and r236 9c6cb815+4ea3c50f on /sdcard).
NOTE: rollback to any pre-r240 anchor uses its OWN PAIRED DB as before; r240
rollback = re-flash r238 img + 4ea3c50f (the previously verified pair).

## 8. Laws held

Zero device contact (no adb/flash/reboot — phone untouched); server minimal
edit with .orig-324 backup BEFORE the edit; no tree deletion/reset (only the
one file changed + backup + /tmp scratch); every claim cites real tool output
(logs/01-34 of this folder); md5 freeze after final write (00_md5s.txt);
checker re-run after ALL writes (31/0); STATUS.md appended with leading-newline
printf; deliverable-freeze law respected (single declaration, no post-declaration
overwrites of declared files — the nop135 addendum happened BEFORE the freeze).
