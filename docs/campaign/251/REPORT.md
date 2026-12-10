# REPORT.md — phase-350-verno001 (r251)

Date: 2026-11-10 19:xx | OFFLINE decode + ONE source edit + server rebuild.
ZERO device contact, ZERO flashes; flash stays Hermes-only per standing law.
Claimed STATUS 19:1x; DONE line follows with leading newline.

## 1. Dispatch vs evidence (what changed and why)

The dispatch ordered: compile the EL1_MIPI families at VERNO 001 with stock-matching
record sizes so the stock HTW DB serves HTC records without regeneration, citing
"phone on-disk records observed at verno 001". Item (1) required mapping the EXACT
vernos from the banked r211-era fsd captures first. That mapping — done first-party
against modem-ver-211/logs/logcat_r211a.txt (425 KB), logcat_r211b.txt (439 KB) and
Temp/r211i_fsd_logcat.txt (441 KB) — REFUTES uniform-001 and replaces it with the
stock-served per-family map:

| family | stock-served verno (fsd bytes) | stock size | r211a evidence |
|---|---|---|---|
| EL30 FEATURE | 000 | 4 B | EL30_000 |
| RX_EVENT 1-14 (EL31-EL3E) | 000 | 302 B | EL31..EL3E_000 |
| TX_EVENT 1-14 (EL3F-EL3S) | 000 | 302 B | EL3F..EL3S_000 |
| PA_TPC_SECTION_DATA 1-14 (EL3T-EL46) | 002 | 1822 B | EL3T..EL46_002 |
| TPC_EVENT 1-14 (EL49-EL4M) | 000 | 74 B | EL49..EL4M_000 |
| PA-CONFIG EL2T-EL2W / EL4N-Q | 000 | 32/366/254/86 / 14/18/10/6 B | _000 reads |
| BYPASS families EL4R-EL51, EL6C-EL6J | 000 | 302/74/1822/2882 B | _000 reads |
| RX_DATA 1-14 (EL52-EL5F) | 001 | 2402 B | EL52..EL5F_001 |
| TX_DATA 1-14 (EL5G-EL5T) | 001 | 2882 B | EL5G..EL5T_001 |
| BYPASS_TX_DATA 1-3 / 4-5 | 001 / 000 | 2882 B | EL5U-W_001 / EL6I-J_000 |

Uniform-001 would have mismatched the _000 stock files (RX_EVENT, TPC_EVENT,
PA-CONFIG, BYPASS) and re-triggered full-family regen — the banked r211b FAIL
replica. The applied fix honors the dispatch GOAL (stock DB serves HTC records
byte-exactly on first read, NO regeneration) via the evidence-mapped revert.

## 2. Work performed (evidence per item)

1. VERNO MAP: fsd captures parsed (unique CMPT file list, r211a/r211i); stock-file
   vernos+sizes extracted (§1 table). Name law: fsd suffix = compiled verno
   (r211b all _001, r211i all _003 after campaign bumps). AUTO-GEN name mapping:
   server build/MT6795_HIAU/LWG_DSDS_CUSTOM/nvram_auto_gen/~nvram_lid_information.log
   (EL30-EL6J = the EL1_MIPI families; EL2T-W/EL4N-Q = PA-CONFIG).
2. DELTA INVENTORY: server nvram_editor_data_item.h vs local generic reference =
   EXACTLY 114 `_VERNO` line pairs, ZERO non-VERNO differences (Compare-Object 228,
   line-aligned diff 114). The campaign bumps were the sole delta.
3. SIZE LAW: nvram_el1def.c defaults = memcpy from LTE_MIPI_*_TABLE[band] /
   SIZE_TABLE[band] (sizeof-form); r211i regen sizes == r211a stock sizes for every
   family ⇒ sizes already stock-matching ⇒ NO nvram_el1def.c edit exists to make
   (dispatch item resolved as already-matching, no edit).
4. EDIT: verno001_revert.py — 114 counted substitutions, per-family count asserts
   (14/14/14/14/14/14/5/5/5/5 + singles), post-parse verification (logs/01).
   Server .orig-350 backup first (793505b9); post-edit md5 16101389; normalized
   byte-identical to the local stock reference (logs/02).
5. LIB RESTORE: libephy.a c941ea24 (phase-347 patched state) → pristine a64961ae
   (patched state preserved as libephy.a.patched-347). Reason: the dispatch's
   expected signature ":135 does not fire" is only meaningful with ACTIVE validators;
   with the bx-lr patch the experiment would be vacuous. r251 vs r247 = EXACTLY the
   verno revert.
6. HOOK REVIEW: nvram_interface.c r211c/r211i hooks (933-1108) decode: LID-range
   based (verno-agnostic), fallback only on walker-unsafe rows. Kept UNTOUCHED
   (single-variable law); declared H-MASK falsifier in FLASH_CLEARANCE.
7. BUILD: PERL5LIB="$PWD:$PWD/tools/perl" perl make.sh new (HIAU LWG_DSDS_CUSTOM);
   Done. gate (log line 1946), Check DB result: 0 x8, zero non-benign errors
   (r251_new.log c985d59a). Fresh ~nvram_lid_information.log (11d2f000): ALL EL
   family vernos == stock map (22 pins verified by the checker; full map in
   logs/03_lidmap.txt).
8. BINARY PROOF (payload delta vs r249.payload, 146 bytes, all classified):
   - 30 B @0x1EC434-0x1EC5E5: 15 ephy wrapper heads restored (14x07b5 + 1x0023)
     = validators ACTIVE again;
   - 114 B @0x87A285-0x87B145 (0x20-stride ltable band): compiled vernos
     {000 x69, 002 x14, 001 x31} — EXACTLY the 114 constants, r249 carried
     {003/001} at the same sites = THE FIX IS IN THE BINARY;
   - 2 B @0x878EA4/0x8957A4: build-timestamp digits (banked benign class).
   Delta confinement gate (G6) passes: no delta outside these classes.
   :387 armed literal 40f28312 @payload 0x476CFA / elf 0x47ECFA (source-only law).
9. GATES: offline_check_phase350.py 42 PASS / 0 FAIL rc=0 (logs/02; bring-up
   disclosed: 2 checker-side defects fixed — the two timestamp sites polluted the
   ltable class in the first run; artifacts were sound throughout).
10. DELIVERABLES: modem-ver-251/ r251.img 0ed6010b (9001400 B, donor envelope
    verbatim from FLASH-VERIFIED r249.img, @0x3C=8994188) + r251.payload.mdbin
    4bee39c3 (9001100 B) + r251.elf dda6edfa (14814272 B) + STOCK HTW DB pair
    5353d505 (dispatch-mandated; fresh-build DB NOT shipped) + 00_md5s.txt +
    PATCH-MANIFEST.json + FLASH_CLEARANCE.txt + this REPORT + checker + logs.

## 3. Expected on boot (for the Hermes verdict)

fsd serves the stock HTC records at _000/_002/_001 (no bumped-verno regen) ⇒ ephy
EVENT/DATA/TPC tables get HTC content ⇒ with validators ACTIVE: ZERO
ephy_rf_error_check.c asserts, ZERO :387/:529, md_s=4 stable, SIM init proceeds.
Falsifiers pre-declared in FLASH_CLEARANCE (H-PARTIAL: assert still fires ⇒ the
offending row is MD-synthesis-internal ⇒ bank, U-339-3 DFSR line; H-MASK: stock-verno
regen files written ⇒ r211i hook rejected HTC records ⇒ next single variable).

## 4. Residual unknowns
- U-350-1: today's on-disk NVRAM state (post-RUU + r211k..r249 lives at 003). The
  fix is correct either way: stock files are served; missing ones come from the
  stock DB (vernos now match); stale _003 files are bypassed.
- U-350-2: record-level HTC DB content (CATD-scrambled; the boot IS the decoder).
- U-350-3: whether the r211i hook passes HTC EVENT records (H-MASK falsifier).

## 5. Tree final state
nvram_editor_data_item.h 16101389 (+ .orig-350 793505b9), libephy.a a64961ae
(+ .patched-347 c941ea24, .orig-346/.orig-347 a64961ae), lte_custom_mipi.c bc591ee4,
nvram_interface.c 9631101c, nvram_el1def.c ffd18bbd; no make/perl running.
