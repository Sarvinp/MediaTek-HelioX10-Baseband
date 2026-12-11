# DESIGN.md — phase-350-verno001

Date: 2026-11-10 19:xx | OFFLINE decode + ONE source edit + server rebuild.
ZERO device contact, ZERO flashes. Inputs: banked r211a/r211b/r211i fsd captures
(modem-ver-211/logs/, Temp/r211i_fsd_logcat.txt), local generic MOLY tree, server
tree READ-then-WRITE (single file edit + pristine-lib restore), build r251.

## 0. Executive verdict (the fix, in three bullets)

1. **The stock-served NVRAM vernos for the ENTIRE EL1_MIPI + PA-CONFIG families are
   byte-proven from first-party fsd captures**: EL30-EL3S/EL49-EL51/EL6C-EL6J at
   verno **000** (r211a capture: stock files read at `_000`), PA_TPC_SECTION_DATA
   (EL3T-EL46) at **002** (stock files at `_002`), RX/TX/BYPASS_TX_DATA at **001**
   (stock files at `_001`), PA-CONFIG (EL2T-EL2W, EL4N-EL4Q) at **000**.
   These values are **exactly the original generic-tree values** (local tree header
   = stock byte-for-byte after revert). The campaign's verno bumps (r211a/b all→001,
   r211c/h→002, r211i→003, r211k PA-CONFIG→001) are the SOLE delta — 114 constants.
2. **Record sizes already stock-matching**: the r211i full-regen sizes (302/1822/74/
   2402/2882 B) equal the r211a stock-file sizes for every family. `nvram_el1def.c`
   defaults are sizeof-form (`SIZE_TABLE[band]` from `lte_custom_mipi.c` statics) —
   NO size edit exists to make. The dispatch's "nvram_el1def.c memcpy sizes" item
   resolves to **already-matching, no edit** (evidence §2.3).
3. **The dispatch's "VERNO 001" uniform target is REFUTED by the captures it cites**:
   uniform-001 would mismatch the stock `_000` files (RX_EVENT/TPC_EVENT/PA-CONFIG)
   and re-trigger full regen — the r211b replica, a banked FAIL class. The correct
   fix = revert the 114 bumps to the stock-served values {000/002/001 per family}.
   This honors the dispatch's own item-(1) mapping and its GOAL ("stock DB serves
   its HTC factory records byte-exactly on first read WITHOUT regeneration").

## 1. The verno map (dispatch item 1) — first-party evidence

### 1.1 Stock-file observations (r211a boot, logcat_r211a.txt, CALIBRAT/ + NVD_DATA/)

| fsd files (r211a capture) | stock verno | stock size | family (auto-gen log names) |
|---|---|---|---|
| EL30_000 | 000 | 4 B | EL1_MIPI_FEATURE |
| EL31-EL3E (14) | 000 | 302 B | RX_EVENT 1-14 |
| EL3F-EL3S (14) | 000 | 302 B | TX_EVENT 1-14 |
| EL3T-EL46 (14) | **002** | 1822 B | PA_TPC_SECTION_DATA 1-14 |
| EL47/EL48_000 | 000 | 170/730 B | MPRADJTBL/AMPRADJTBL |
| EL49-EL4M (14) | 000 | 74 B | TPC_EVENT 1-14 |
| EL4N-EL4Q_000 (NVD_DATA) | 000 | 14/18/10/6 B | RXON/TXON/RXOFF/TXOFF_BPIOFFSET |
| EL2T-EL2W_000 | 000 | 32/366/254/86 B | BAND_INDICATOR/RX/TX_PDATABASE/RF_IO |
| EL4R_000, EL4S-U(302), EL4V/X/Y(74), EL4Z+EL50+EL51(1822) | 000 | — | BYPASS_FEATURE/TX_EVENT/TPC_EVENT/PA_TPC 1-3 |
| EL52-EL5F (14) | **001** | 2402 B | RX_DATA 1-14 |
| EL5G-EL5T (14) | **001** | 2882 B | TX_DATA 1-14 |
| EL5U-EL5W (3) | **001** | 2882 B | BYPASS_TX_DATA 1-3 |
| EL6C/6D(302) EL6E/6F(74) EL6G/6H(1822) EL6I/6J(2882) | 000 | — | BYPASS_TX_EVENT/TPC/PA_TPC/TX_DATA 4-5 |

Name law: fsd filename = base-36 LID (`EL31` …), suffix = the verno the MD compiled
(r211b capture all `_001`, r211i capture all `_003` after the campaign bumps).

### 1.2 Serving law (byte-proven)

The MD requests `ELxx_<compiled verno>`; missing file ⇒ regen from tree defaults
(`nvram_get_eL1_default_value_to_write` → `nvram_el1def.c` → `lte_custom_mipi.c`
statics), written at the compiled verno. Evidence: r211b all `_001`, r211i all
`_003` regens; r211a mixed `_000/_001/_002` reads under generic vernos; r211i
capture still serving `_000` PA-CONFIG files (compiled 000 at that era).

### 1.3 Stock == generic tree (the decisive alignment)

The LOCAL generic tree header (pre-campaign) verno values match the stock-file
observations 1:1 across all 114 constants — including the non-uniform cases
(PA_TPC 002, DATA 001, BYPASS_TX_DATA 1-3=001/4-5=000). The server header vs local
differed by EXACTLY 114 `_VERNO` lines and NOTHING else (Compare-Object 228 lines,
0 non-VERNO; line-aligned diff 114, all `_VERNO`). After the revert, the server
file is **normalized-byte-identical to the local stock reference** (0 differing
lines, logs/02).

## 2. The edit (dispatch item 2)

### 2.1 What changed
`interface/service/nvram/nvram_editor_data_item.h`: 114 verno constants reverted
to stock. Per-family:
- PA-CONFIG 8 LIDs (EL2T-EL2W BAND_IND/PDATABASE/RF_IO + EL4N-Q BPIOFFSET): 001→000
- EL30 FEATURE + RX_EVENT 14 + TX_EVENT 14 + TPC_EVENT 14: 003→000
- PA_TPC_SECTION_DATA 14: 003→002
- RX_DATA 14 + TX_DATA 14: 003→001
- BYPASS: FEATURE 1 + TX_EVENT 5 + TPC_EVENT 5 + PA_TPC 5 = 003→000;
  TX_DATA 1-3 003→001, 4-5 003→000
md5: pre 793505b9…(.orig-350) → post 16101389abbf41c506cbd88ace5aa0ef.
Script `verno001_revert.py` (114 counted substitutions + per-family count asserts
+ post-parse verification). Report logs/01_edit_report.txt.

### 2.2 What did NOT change (single-variable law)
- `nvram_el1def.c` ffd18bbd UNTOUCHED — memcpy sizes are `SIZE_TABLE[band]`
  (sizeof-form); r211i regen sizes == r211a stock sizes ⇒ already stock-matching.
- `lte_custom_mipi.c` bc591ee4 UNTOUCHED (r247 CW stock rows intact).
- `nvram_interface.c` 9631101c UNTOUCHED — the r211c/r211i read-path validation
  hooks stay live; they only fall back to defaults on walker-unsafe rows
  (elm/evt_type>2 or zero-subfreq rows). HTC records that pass are served as-is.
  Declared risk: if an HTC EVENT record carried a PA(3) row the hook would mask
  it — falsifiable via fsd (stock-DB record served vs regen'd files, §4).
- `libephy.a` restored to PRISTINE a64961ae (was c941ea24 = phase-347 all-16
  bx-lr state; preserved as libephy.a.patched-347). REQUIRED so the dispatch's
  expected signature ":135 does not fire" is a REAL test — with the bx-lr patch
  active the validators cannot fire regardless and the experiment would be
  vacuous. r251 vs r247 = EXACTLY the verno revert (r247 = pristine lib + CW fix,
  no verno delta of that shape since).

### 2.3 verno-consistency consequences (checked)
- Consumers of the VERN macros: NVRAM ltable + Cgen DB generator (both rebuilt
  from the header) — consistent by construction; `Check DB result: 0` gate.
- The r211i hook uses LID ranges (verno-agnostic) ✓.
- Fresh-build DB would carry the stock vernos; the SHIPPED pair is the STOCK HTW
  DB 5353d505 (dispatch-mandated; its records carry the same stock vernos +
  HTC content). A/B precedent: r247.img + stock DB boots with RF up (r249 probe).
- No other tree file references the EL1/PA-CONFIG VERN macros (diff closed).

## 3. Build law
`PERL5LIB="$PWD:$PWD/tools/perl" perl make.sh new` (HIAU flavor LWG_DSDS_CUSTOM),
log /root/r251_new.log; gates: `Done.` + `Check DB result: 0`, zero non-benign
errors; fresh ~nvram_lid_information.log must show the stock vernos.

## 4. Expected signatures / falsifiers (for FLASH_CLEARANCE)
- H-FIX: fsd serves stock HTC records at _000/_002/_001 (NO full-family regen at
  a bumped verno); ephy EVENT tables get HTC content; ZERO ephy_rf_error_check.c
  asserts (validators ACTIVE in r251); ZERO :387/:529; md_s=4 stable; SIM init.
- H-PARTIAL: stock records served but an ephy validator still trips (e.g. :135
  (0,1,3)) ⇒ the offending row is synthesized from a non-record source ⇒ bank;
  the wall is inside the MD synthesis itself (U-339-3 DFSR capture line).
- H-MASK: if fsd shows EL31-class files regen'd AT THE STOCK VERNOS anyway ⇒ the
  r211i hook rejected the HTC records ⇒ hook is the next single variable.

## 5. Residual unknowns
- U-350-1: exact on-disk NVRAM state TODAY (post-RUU + r211k..r249 lives at verno
  003). Either way the fix is correct: existing stock files are served; missing
  ones come from the stock DB (vernos now match); stale _003 files are bypassed.
- U-350-2: record-level content of HTC DB records (CATD-scrambled; untestable
  offline — the boot IS the decoder).
