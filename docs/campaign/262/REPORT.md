# REPORT.md — modem-ver-262 (r262 EVENT-default sanitation round)
Built: 2026-11-14 | Executor: opencode (AUTHORIZATION-PACKAGE-E E-3: OPTION 3 then OPTION 2)
Single-variable law: EVENT-default table CONTENT only (padding rows + zero fill).
NO device contact this round. img staged; flashing DISARMED (AUTHORIZATION-PACKAGE-r262).

## 1. What the evidence showed (OPTION 3, phase-363 — full trail in phase-363-tpc-constructor-trace/)
The :135 assert (`EPHY_ErrorCheck_TRx_Event_Type` @0x1EC530, `movs r2,#0x87`) fires from the
MIPI scheduler TRX_EVENT configure walk (`mipi_sch_trx_subband_evt_data_configure_process`
@0x1EB1D4, 25x12B row walk, BL @0x1EB424). Decoded EXACTLY (f06-f08):
- walk law: per row, V=u16@(row+6)=evt_type must be 0/1/2 (0=END terminates the walk,
  1/2 skipped unless == the pass's expected evt); ANY OTHER evt -> assert(0, r0, elm@+0)
  where r0 = the slot context index passed by rx/tx_con_table_post_process.
  E1.1 correction: the 2nd print arg is the walk's r0 ARG directly (no +1), 3rd = elm@+0.
  elm/word0 is NEVER checked by the walk (only printed).
- the walk INPUT = 300B blocks staged (memcpy 0x12C) from the RX/TX EVENT ptr-array slot
  tables by `ephy_rf_setRFMipiDataTable` (@0x1EBEF8, DRDI-status-gated) ->
  `mipi_dram_data_composite` (@0x1EBC5C) -> post_process -> walk.
- **ROOT CAUSE**: the compiled EVENT default tables are 12-48B (1-4 rows) but the staging
  copies 300B — **rows beyond the table = adjacent .data bytes walked as phantom EVENT rows**.
  EXACT (0,1,3) reproduced OFFLINE: RX[1] = `LTE_Band1_MIPI_RX_EVENT` @0xF2798388 (48B, 4
  valid rows) — walk row4 @0xF27983B8 = the head of `LTE_Band3_MIPI_TX_DATA` (next .data
  table, bytes 03000200 02000f00 cc421c00 = elm=3(PA), st=2, sp=2, **evt=15**, off=0x1C42CC)
  -> evt=15 not in {0,1,2} -> **assert(0, 1, 3)** = THE banked dmesg signature.
- content-invariance PROVEN: the serve path (`ephy_read_nvram_rf_by_band_data` @0x1E935C:
  LID=base-1+band -> nvram_external_read_data(LID,1,tmp300,ldi->size=300) -> r211i guard ->
  memcpy(ptr_array[band], tmp, SIZE_TABLE[band]=48)) writes ONLY the first 48B per slot —
  phantom rows 4+ are NEVER served over → the assert is byte-identical through every store/
  DB/regen variation. (E1.2's 260/520/130 = genuine evt values of served rows — the r211i
  guard swaps those records to defaults; defaults had the SAME phantom problem.)
- **E1.4 TPC hypothesis REFUTED**: all 15 TPC_EVENT defaults = zero rows in .bss (tree
  initializers are all-NULL → C zero-init places them in .bss; BSS symbol sizes match source).
  Their "constructor" is the C zero-init; produced rows = zeros → walk terminates immediately.
- ±2B CLOSED: NVRAM store file = [payload(ldi->size)][chksum u16 LE]
  (nvram_drval_fat.c:1691 write, :1088-1093 verify; nvram_util split-byte checksum law).
  EL31-class: 302B file = 300B payload (ldi->size=300, descriptor len=300 @0xF277FB0C)
  + trailing chksum (verified 0x0445 by law on banked EL31_000). The r211i validator's
  `size%12` gate sees 300 → PASSES → content validation genuinely runs.

## 2. The r262 edit (G1)
`custom/modem/el1_rf/MT6795_LTE_MT6169_CUSTOM/lte_custom_mipi.c`
- prestate md5 bc591ee4 (verified pre-edit); backup `.orig-362` (same md5) taken FIRST.
- edit script /tmp/r262_edit2.py (md5-gated upload b9089bab; local scripts/r262_edit.py):
  pads every ACTIVE-branch EVENT-family initializer with zero rows to its descriptor class:
  RX/TX_EVENT + BYPASS_TX_EVENT -> 25 rows (300B); TPC_EVENT + BYPASS_TPC_EVENT -> 6 rows (72B).
  120 tables padded (base/Set1/Set2/bypass). Inactive `#else //IS_MIPI_FRONT_END_ENABLE`
  duplicates skipped. Existing rows UNTOUCHED (incl. LTE_Band5_MIPI_TX_EVENT PA rows —
  walk-legal evt=1/2; adjudicated in O3 report §law). No other file touched.
- poststate md5 d19e76bc; in-script re-parse verify: 120/120 at target.

## 3. Build (G2)
`perl make.sh new HIAU LWG_DSDS_CUSTOM` (PERL5LIB env-only law), server pid 2717734,
"Done." @/tmp/r262_new.log:1946; the 3 known benign log lines only (tool-chain notice +
kal_error_str DB warnings). Products: ELF 14814272 (f214ccf0), MDBIN 9011564 (8082443b),
tree DB c906697a (BANKED, not paired).

## 4. Packaging (G-pack)
r262.img = donor r253 hdr64 (b25097e8) + r262 payload (8082443b) + donor tail236 (a7370f1f)
= 9011864B, md5 f40c7d39. Donor-verbatim envelope law (round5-proven scheme).

## 5. Offline gates (G3) — ALL rc=0
| Gate | Script | Result |
|---|---|---|
| :135 evidence + r262 walk-clean | offline_check_phase363.py (phase-363) on r253.elf | 13 PASS/0 FAIL (incl. (0,1,3) signature + chksum law) |
| :135 evidence + r262 walk-clean | same checker on r262.elf | 13 PASS/0 FAIL — **45/45 walk windows CLEAN** (RX/TX/TPC x 15 slots) |
| zero logic drift | scripts/r262_inventory_chain.py | 19 PASS/0 FAIL — FUNC name-set + sizes IDENTICAL (41444 funcs); 17 :135-chain functions identity-mod-imm / moved-ptr-words-only |
| descriptor/consumption | checker G3 | RX/TX len=300, TPC len=72 descriptors intact; consumers at unchanged .text addresses |
| packaging | scripts/r262_pack_verify.py | donor envelope verified |
| payload census | scripts/payload_census.py | 19691 shifted-address runs + 10464B growth; classes = ELF-classified shifts |

ELF diff classification (scripts/r262_diff_classify.py + inventory_chain):
- FUNCTION INVENTORY LAW: all 41444 FUNC symbols same names, same sizes, moved addresses
  only => NO logic restructuring anywhere in the image.
- :135-chain deep identity: all 17 functions identity-mod-imm (immediates = moved addresses
  only); literal pools = moved-pointer words (incl. uniform +0x28E0 BSS shift from the padded
  zero tables); sub_helper range 0x1EB560+644 verified.
- .data deltas confined to: EVENT tables (padding), *_SIZE_TABLEs (new sizeof), descriptor
  ptr values (linker), moved-pointer words, timestamp strings, symtab metadata.

## 6. MASKING-LAW consequence analysis (directive requirement)
- The EVENT family compiled defaults are the SERVE DESTINATIONS (C.3.1 law) — but the serve
  writes only SIZE_TABLE[band] bytes (48/24/12/72) per slot; the padding makes table size ==
  the copied length == descriptor class size, so **serve, guard, default-writer, staging and
  walk now all agree on 300B/72B — the phantom-row region no longer exists**.
- r211i guard swap behavior (directive's exact question): invalid served records are swapped
  to defaults -> defaults are now padded clean (all rows elm/evt in law) -> walk terminates
  at the first pad zero row -> NO :135. Valid served records -> 48/72B valid content copied
  into the padded table; pad rows still zero-terminate the walk -> NO :135. BOTH branches die.
- Store writes: none required; the store keeps its records (stock DB resident, no DB flash).
- No masking exposure remains for this family: the sanitize targets ARE the serve destinations.

## 7. Rollback anchors
r206b cbddd922 + stock DB 5353d505 (unchanged law). Server rollback: .orig-362 (bc591ee4).
