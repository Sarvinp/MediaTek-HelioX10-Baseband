# TRANSFER-MAP.md — phase-360 STAGED-STOCK-TRANSFER inventory (PLAN sec 2 format)

Phase: phase-360-stock-transfer-map | 2026-11-11 | OFFLINE (zero device contact, zero flashes)
Byte-citation sources (md5-verified, logs/01): stock img **60ec997c** (real-phone-backup/firmware/stock_verified_20261021/modem_1_lwg_n.img, 9248164 B), **r247.elf db68844b** (modem-ver-247).
Record-source legend: **gone251** = phase-352 quarantine (pre-campaign-generation store copy) · **stockregen** = phase-356 stock-phone regen (stock img+DB cold boot after full store quarantine) · **binregion** = phase-354 decode of the stock DB's bin region.
**Master law (logs/04, every EL LID): gone251 == stockregen byte-identical** — the stock-class generation is fully recovered and triple-anchored where binregion exists.

## Anchor chain (PLAN sec 3) — the real :135 failing validator

`EPHY_ErrorCheck_TRx_Event_Type` (:135) ← walk `mipi_sch_trx_subband_evt_data_configure_process` 0x1EB1D4 (guard 0x1EB414 whitelist {1,2}; call site 0x1EB424 `bl 0x1EC530`; 25×12B loop) ← **runtime synthesis pool 0xF31C4324+0x18\*band** written by `mipi_sch_tx/rx_con_table_post_process` 0x1EB478/0x1EB94C ← synthesis inputs (phase-348 sec-1 chain, r247.elf re-verified logs/02): config buffer (SetCustomData arg 0x00EA0200 @0x175178) + **NVRAM-served families** read by `EPHY_RF_READ_NVRAM_DATA_ALL` 0x1E9455 / `ephy_read_nvram_rf_by_band_data` 0x1E935D into grp4 @0xF277FB04 / grp5 @0xF277FBDC / **PA-CONFIG pool @0xF277FB64** (descriptor bytes `40 0b 00 00 44 dd 79 f2` @file 0x867B64 — intact, checker B4).

## INVENTORY

Status classes: **MATCHES** (stock-class == tree/served, no transfer) · **DIFFERS** (byte evidence, transfer candidate) · **AMBIGUOUS** (destination or content unresolved → NO-GO that package) · **ABSENT-BENIGN** (absent both sides).

### F1. EPHY custom-config buffer (SetCustomData) — MATCHES
| field | value |
|---|---|
| identity | image-resident config literal @0x175178 = `00 02 ea 00` (r247.elf file 0x17D178, logs/02) |
| stock source | stock img config region (phase-349 decode logs/03: template content **byte-identical** stock-vs-ours; 0x00EA0200 is the g_rfDrvParam BSS pointer, identical both sides) |
| destination | DRV_DSP_Boot_Proc 0x174D08 → EPHY_RF_SetCustomData 0x1E8E1C (both sides code-identical, phase-349 code-identity 0.957–1.000) |
| status | **MATCHES** (phase-349 falsification: no config-buffer delta exists) → no transfer. |

### F2. EL1_MIPI EVENT families (EL30–EL4M, 302/74 B records) — DIFFERS (binding), content root = F4
| family | LIDs | record size | stock-class md5 classes (stockregen==gone251, logs/04) | tree/served (live store) classes |
|---|---|---|---|---|
| RX_EVENT t1–t11 | EL31–EL3B | 302 B | 16155c32 (t1–t7) / b6f1c9a7 (t8,t10,t11) / 0ed5d616 (t9) | mixed 77bc24d8/ed7fc108/70d4ec67/16155c32 … |
| RX_EVENT None t12–t14 | EL3C–EL3E | 302 B | ed7fc108 (**all-zero** rows, census logs/04) | 16155c32-class (tree binds real bands to None slots) |
| TX_EVENT t1–t11 | EL3F–EL3P | 302 B | d8ee1bf8 (t1,t2,t3,t5,t7) / 44300278 (t4) / e3618dc3 (t6,t9) / 23d68bb2 (t8,t10,t11) | e169360c/374f2fcd/60131ad7/5cb4b9de … |
| TX_EVENT None t12–t14 | EL3Q–EL3S | 302 B | ed7fc108 (all-zero) | 5cb4b9de-class |
| TPC_EVENT t1–t11 | EL49–EL4J | 74 B (6×12B rows) | a5c09242 (t1,t2,t3,t5,t6,t7) / fe9614c4 (t4,t8,t10,t11) / 9eb7c1bd (t9) | **3d67651d all-zero** (third generation, phase-359-Q3 open) |
| TPC_EVENT None t12–t14 | EL4K–EL4M | 74 B | 3d67651d (all-zero) | 3d67651d — MATCHES |
| FEATURE | EL30 | 4 B | 13cae8e6 | 13cae8e6 — MATCHES |
| word0 census | — | — | **stock itself carries word0==3 rows** (RX t7–t10, TX t1–t11, TPC t1–t11; logs/04) — the real phone TOLERATES them (phase-350 smoking gun) | tree emits word0=3 into the walked arrays (:135 fires) |

Consumption path: ccci_fs → `nvram_external_read_data` 0x483231 → ltable (CACHED_EXTSRAM_NVRAM_LTABLE @0xF39A9DD8; core/factory/adc tables @0xF39AA258/0xF39AC258/0xF39AD018) → serve-not-regen of valid on-disk `<LID>_<VERNO>` files (phase-352 law) → verno-miss fallback = `nvram_get_eL1_default_value_to_write` 0x482AD9 → `nvram_el1def.c` memset0+memcpy from `LTE_MIPI_*_EVENT_TABLE[band]` / `LTE_MIPI_*_EVENT_SIZE_TABLE[band]` (nvram_el1def.c:311–343) → statics = **macro-bound pointer arrays** in lte_custom_mipi.c:179+: `{LTE_BandNone_MIPI_RX_EVENT, LTE_MIPI_RX_EVENT(BAND_INDICATOR1), …}` (token-paste law, el1_rf_public.h:166–195 `b##_MIPI_RX_EVENT`).
Status: **DIFFERS via F4** (the per-target binding is the stock-vs-tree delta; same-band table content is byte-identical: LTE_Band1_MIPI_RX_EVENT 48 B → 7 stock hits at 0x8A1310…, LTE_Band1_MIPI_TX_EVENT 24 B → 5 stock hits, logs/03).
Transfer: **Package B** (staged after A; requires BAND_INDICATOR remap + authored LTE_Band20_MIPI_* material: census shows Band20 = 0 of 7 MIPI families while RampData/RSSIGainTbl/PaOctLevData/EtVinLutData already exist for Band20; server census in REPORT sec-2).

### F3. EL1_MIPI RX/TX/BYPASS DATA + PA_TPC_SECTION (EL3T–EL46, EL52–EL6J) — MATCHES content / DIFFERS verno-schema (Package C candidate)
| family | evidence |
|---|---|
| RX_DATA EL52–EL5F (2402 B) | stockregen == gone251 == live store generations **identical md5s** (EL52 68eeb6f0 across _001/_003/regen) — **MATCHES** |
| TX_DATA EL5G–EL5T (2882 B) | same (EL5G fb01a144 across all generations) — **MATCHES** |
| BYPASS EL6C–EL6J | stockregen == live == gone251 identical — **MATCHES** |
| PA_TPC_SECTION EL3T–EL43 (1822 B) | served at verno 002 = tree-class content (live EL3T_002 30921555) vs stock-class _003 mirror (4556c47a == stockregen EL3T_003) — **DIFFERS at the served verno**; the stock-class bytes are ALREADY on disk as the _003 mirror (serve picks _002 → tree-class). Phase-355 join: 11 LIDs NAME-ONLY (req 002 vs mirror 003); proven serve-fail mechanism (phase-353 F4, nvram_io.c:2818 family) |
| PA_TPC_SECTION EL44–EL46 | 26ffc965 identical across _002/_003/regen — **MATCHES** |

### F4. PA-CONFIG family (EL2T/EL2U/EL2V/EL2W + EL4N–EL4Q, verno 001) — **DIFFERS → Package A**
The only family whose stock content passes the verno gate (phase-348 sec-1.2) AND the sole :135-closure input never varied in any campaign falsification (r211i/r211k/r215/r247/r249/r251/r253 all varied OTHER layers with :135 byte-identical — phase-350 SAME-FEED verdict).
Structural law (el1_rf_public.h:830–905; sizes binary-proven on r247.elf):
| LID | record | payload | type (ephy_rf_custom_data.c line) | consumption |
|---|---|---|---|---|
| EL2T BAND_INDICATOR | 32 B | 30 B = 15×u16 | `lteBandIndArray[15]` (:285) → nvram_el1def.c:243–245 | **the device band configuration** — per-target band map feeding ephy/EVENT synthesis |
| EL2U RX_PDATABASE | 366 B | 364 B = 14×26 B | `ERF_RX_PDATABASE[14]` (:404) → nvram_el1def.c:251 | per-target RX calibration database → PA-CONFIG pool 0xF277FB64 |
| EL2V TX_PDATABASE | 254 B | 252 B = 14×18 B | `ERF_TX_PDATABASE[14]` (:551) → :257 | per-target TX calibration database |
| EL2W RF_IO | 86 B | 84 B = 14×6 B | `ERF_RF_IOBASE[14]` (:669) → :287 | per-target RF IO switch config |
| EL4N–EL4Q BPIOFFSET | (absent) | 12/16/8/4 B statics | `ERF_RXON/TXON/RXOFF/TXOFF_BPIOFFSET` | ABSENT-BENIGN: absent in store/regen/binregion on BOTH sides (phase-355 MISSING-4; phase-357 NVD-SURVIVAL law); static bytes needle-MATCH stock (RXON @stock 0x89979A, TXON 0x8997A6, RXOFF 0x8994D4, TXOFF 0x8997B6, TPC_OFFSET 0x899D4A — logs/03) |

Content-diff (RX/TX_PDATABASE caution law — DONE before transfer decision, logs/05/06):
- **Band list**: stock `[None,1,3,5,7,8,20,28,38,39,40,41,None×3]` vs tree `[None,1,3,7,17,38,39,40,41,8,5,None×4]` — **stock carries the M9e factory band set incl. Band20+Band28; the tree carries Band17 instead and orders targets differently.** Per-target band mismatch at t3 (7↔5), t4 (17↔7), t5 (38↔8), t6 (39↔20), t7 (40↔28), t8 (41↔38), t9 (8↔39), t10 (5↔40), t11 (None↔41).
- **RX_PDATABASE**: 11/14 targets differ; stock pr1/pr2 words populated (e.g. t0 {0x00E1,0x4000}×2) vs tree (t0 {0x1200,0x0810}×2-pattern); 4/12 words differ per populated target.
- **TX_PDATABASE**: 11/14 targets differ (2–4/8 words each).
- **RF_IO**: 11/14 targets differ (e.g. t0 stock rxio=2/rxdio=3 vs tree 0/1).
- Semantics: bytes decoded per PDATA_SET_T{data_h,data_L}/ERF_*_T struct law; **roundtrip serialization byte-exact** (logs/06, checker B1).

### F5. CW tables (INITIAL/SLEEP/ASM) — MATCHES since r247
Stock @0x8A8174/0x8AA6FC/0x8A4394 (logs, phase-345 sec-3); transplanted r247 (htc345 rows, byte-equal) — no action.

### F6. MT3K/M/O/Q 2G-MIPI cal (verno) — MATCHES since r253 (flashed, verdict banked 11-11 06:2x)

## TRANSFER DECISION (PLAN sec 2-3)
- **Package A = F4 PA-CONFIG 4 records** (SERVER SOURCE ROUTE — definitions unambiguous: single-site initializers in ephy_rf_custom_data.c, macro-free literal stock initializers, types/sizes/externs unchanged; consumer nvram_el1def.c untouched). Selected: smallest set whose dependencies are complete — every other :135-closure input (F1 config buffer, F2 EVENT records, F6 DB) was already varied with zero :135 effect; PA-CONFIG is the sole never-varied input and carries the stock band configuration.
- **Package B** (staged, only if :135 persists): BAND_INDICATOR1..14 remap (lte_custom_rf.h:249–262) + authored Band20 MIPI table material + RX/TX_EVENT/TPC_EVENT array rebind to the stock order.
- **Package C** (staged): PA_TPC_SECTION verno 002→003 alignment (11 LIDs) per phase-355 F4 law.
- **NO-GO rows**: none — no family has an ambiguous destination; F3 DATA families need no transfer (content matches); EL4N–EL4Q ABSENT-BENIGN.
- RX/TX_PDATABASE content-diff: DONE (above + logs/05) before any transfer decision, per PLAN sec 2 rule.
