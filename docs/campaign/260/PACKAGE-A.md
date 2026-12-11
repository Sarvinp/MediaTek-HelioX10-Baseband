# PACKAGE-A.md — phase-360 selection, dependencies, exact byte ranges (PLAN sec 3)

## Selection verdict
**Package A = the PA-CONFIG family (EL2T/EL2U/EL2V/EL2W) — 4 NVRAM records, transferred via SERVER SOURCE ROUTE into `modem/ephy/ephy_ext/ephy_rf_custom_data.c` (4 literal stock-class initializer blocks). r260 = tree(post-r253) + this edit ONLY.**

## Why this is the smallest dependency-complete set (anchor chain)
1. The real failing validator: `EPHY_ErrorCheck_TRx_Event_Type` :135 — fires on a word0=3 row inside the 25×12B walk arrays (`mipi_sch_trx_subband_evt_data_configure_process` 0x1EB1D4, guard 0x1EB414, call 0x1EB424, r247.elf db68844b).
2. Those arrays are RUNTIME-synthesized at pool 0xF31C4324+0x18*band by `mipi_sch_tx/rx_con_table_post_process` (0x1EB478/0x1EB94C).
3. Synthesis inputs (phase-348 sec-1, phase-346 T2 verdict): image-resident config buffer + **PA-CONFIG content** (pool @0xF277FB64) + per-band NVRAM families.
4. Banked falsification closure: config buffer (r249 A/B), DB content (r249), EVENT records (r211i/k, r251), CW tables (r247), verno serving (r251), MT3K cal (r253) — **every one varied with :135 (0,1,3) persisting byte-identical**. PA-CONFIG content was NEVER varied (r211i "regen" wrote tree-class; r215 wrote tree-factory-class; no campaign life ever served the 4d42203a/0444c486/18a5eab8/87c8605f stock-class bytes).
5. The transfer also flips the **device band configuration** (EL2T = lteBandIndArray): tree binds `{1,3,7,17,38,39,40,41,8,5,None×4}` vs stock factory `{None,1,3,5,7,8,20,28,38,39,40,41,None×3}` — the phone's real band set (20+28, no 17). This is the plan-hypothesized "band/mimo config" glue and the mapped root difference (TRANSFER-MAP F4).

## Dependencies (all complete)
| dependency | state |
|---|---|
| ltable schema/vern os | UNCHANGED (PA-CONFIG compiled verno 001 both sides; record sizes 32/366/254/86 B unchanged; NVRAM_EF_EL1_*_SIZE = sizeof-based, untouched) |
| consumers | nvram_el1def.c:243–287 memcpy sites UNTOUCHED (types/externs identical) |
| serve mechanism | verno-001 serve-miss → regen-from-defaults law (phase-348 sec-2): stale tree-class store files are bypassed by the miss; regen writes the NEW stock-class defaults at `_001` (mechanism proven live by phase-352/353: regen wrote `_001` tree-class previously) |
| DB pair | stock HTW 5353d505 — its bin-region PA-CONFIG records are byte-identical to the package bytes (binregion == gone251 == stockregen, checker A5/A6) → serve/regen/DB all converge on stock-class content |
| code | ZERO code deltas (data-only initializer replacement, same types) |
| BPIOFFSET EL4N–EL4Q | ABSENT-BENIGN both sides; static bytes needle-match stock (checker B5) — no dependency gap |

## Exact byte ranges — stock side (source of authority, 3-way agreement)
| record | stock-class payload md5 | on-disk authority (all byte-identical) |
|---|---|---|
| EL2T (30 B) | 63e74fd5aa1d24763c87377481862daa | phase-352 quarantine `pre_corruption_store_tmp/EL2T_000.gone251` == phase-356 `regen_cal/EL2T_000` == phase-354 `decoded/binregion/EL2T_000.bin` |
| EL2U (364 B) | 2bf505cd78ac89a442961ab44c67e309 | same triple (EL2U) |
| EL2V (252 B) | c8bd514d385620cd9d291cc9313040ea | same triple (EL2V) |
| EL2W (84 B) | 0a3d82afacf541dd47e1335e31898a1f | same triple (EL2W) |
Raw payload hex embedded in evidence/package_a_init.json (roundtrip-verified byte-exact, checker B1).

## Exact byte ranges — destination side (server source)
File: `modem/ephy/ephy_ext/ephy_rf_custom_data.c` (prestate 510fe2343087b56790699edfebcbce9c → poststate **37d2720a75b00725633310174daf16b7**; CRLF preserved; `.orig-360` = pristine prestate).
| block | lines (1-indexed) | replaced initializer | compiled VA (fresh r260.elf) |
|---|---|---|---|
| lteBandIndArray | 285–302 (18 ln) | 15×LTE_Band literal stock band list | 0xF277961C region (lit @elf-file 0x86861C) |
| ERF_RX_PDATABASE[14] | 404–548 (145 ln) | 14×{band, 6×PDATA_SET_T} literal | 0xF27801AE (elf-file 0x8681AE) == EL2U payload |
| ERF_TX_PDATABASE[14] | 551–667 (117 ln) | 14×{band, 4×PDATA_SET_T} literal | 0xF278000A (elf-file 0x86800A) == EL2V payload |
| ERF_RF_IOBASE[14] | 669–686 (18 ln) | 14×{band, rxio, rxdio, txio} literal | 0xF277FF42 (elf-file 0x867F42) == EL2W payload |
Apply script: `phase-360-stock-transfer-map/scripts/p360_s07_apply_r260.py` (server md5 389647cab019bf1145f67c0c75219be1; hard anchors 8/8; postcheck 11/11; self-restore on any failure — proven live on the first-run postcheck abort: prestate restored EXACT).

## Build proof (Gate C, all green — offline_check_phase360.py 23 PASS / 0 FAIL rc=0)
- Build: `PERL5LIB="$PWD:$PWD/tools/perl" perl make.sh new HIAU LWG_DSDS_CUSTOM` → `Done.` ×1 + `Check DB result: 0` ×8 + zero fatal/Error1/Error2 (logs/make_new_r260.log).
- **Compiled-equality proof**: fresh r260.elf ERF_RX_PDATABASE/ERF_TX_PDATABASE/ERF_RF_IOBASE bytes == stock payloads md5-exact (2bf505cd/c8bd514d/0a3d82af); lteBandIndArray literal present at 0x86861C (server-side run, this file's companion log).
- **Payload delta vs r253** (e1a4ea64 → ea323690): 176 B in 6 clusters = the 4 PA-CONFIG regions (0x845C84/0x845D50/0x845EF4/0x846362) + 8 build-timestamp bytes at the banked ts sites (0x878EA4/A7, 0x8957A4/A7) — **ZERO unclassified bytes** (single-variable law PASS).

## Artifacts (modem-ver-260/)
modem_1_lwg_n.img **31d25b404c651601333337d89054162c** (9001400 B, donor envelope = FLASH-VERIFIED r253.img 89b2bfeb: hdr64+tail236 verbatim, @0x3C=8994188) + r260.payload.mdbin **ea3236902e1d764f33c35fd7a26ee7eb** (9001100 B) + r260.elf **102cd919c9dbc3c574bf830846151734** + PAIR stock DB **5353d505bee56ff8e70e47a8fd96d09f**.
