# REPORT.md — phase-360-stock-transfer-map (STAGED-STOCK-TRANSFER PLAN sections 2–4)

Date: 2026-11-11 | Mode: OFFLINE analysis + SERVER SOURCE ROUTE apply+build (zero device contact,
zero flashes; phone untouched; flash = Hermes per standing law after this clearance).
Claimed in agent-bridge/STATUS.md 10:0x; DONE line follows with leading newline.

## 0. Executive verdict
1. **The mapped root difference is the DEVICE BAND CONFIGURATION + PA-CONFIG calibration class.**
   The stock phone's PA-CONFIG records (EL2T/EL2U/EL2V/EL2W) carry the M9e factory band set
   `[None,1,3,5,7,8,20,28,38,39,40,41,None×3]` while every tree generation wrote
   `[None,1,3,7,17,38,39,40,41,8,5,None×4]` (Band17 substituted for Band20+Band28, different
   target order) with tree-generic PDATABASE/RF_IO content. The stock-class bytes are fully
   recovered and triple-anchored: phase-352 `.gone251` quarantine == phase-356 stock-phone regen ==
   phase-354 DB bin-region decode, **byte-identical on every LID** (logs/04).
2. **Package A = the PA-CONFIG 4-record transfer** (PLAN sec 3 smallest dependency-complete set,
   anchored to the :135 validator chain) — selected because every other :135-closure input was
   already varied with zero effect (config buffer r249, DB r249, EVENT records r211i/k+r251, CW
   r247, verno r251, MT3K r253) and PA-CONFIG is the sole never-varied input, carrying the band
   configuration into the synthesis chain (pool @0xF277FB64).
3. **r260 delivered with a 176-byte single-variable binary delta** (4 PA-CONFIG regions + 8
   build-timestamp bytes at the banked ts sites), compiled-equality proven on the fresh ELF
   (ERF_RX_PDATABASE == 2bf505cd, ERF_TX_PDATABASE == c8bd514d, ERF_RF_IOBASE == 0a3d82af,
   lteBandIndArray literal @0x86861C), offline checker **23 PASS / 0 FAIL rc=0** (Gates A/B/C).

## 1. What was done (evidence per item)
1. **Inputs + md5 gate** (logs/01): stock img 60ec997c, r247.elf db68844b, r247.img 3186e3c5,
   r251.img 0ed6010b, stock DB 5353d505, three record stores (571/265/181 files) — all EXACT.
2. **ELF family map** (logs/02): PT_LOAD table; :135 chain anchors re-verified (walk 0x1EB1D5,
   validator 0x1EC531, con-table post-process 0x1EB479/0x1EB94D, SetCustomData 0x1E8E1D,
   config literal 0x175178 = `00 02 ea 00`); PA-CONFIG defaults found as ELF statics
   (ERF_RX_PDATABASE 364 B @0xF27801AE, ERF_TX_PDATABASE 252 B @0xF278000A, ERF_RF_IOBASE 84 B
   @0xF277FF42, lteBandIndArray needle @0x86861C); EVENT pointer/size tables mapped.
3. **Stock-img mapper** (logs/03): marker-base law re-verified (STACKEND 0x888258+0x80n);
   tree per-band EVENT rows needle-hit stock (LTE_Band1_MIPI_RX_EVENT 48 B → 7 hits at
   0x8A1310/0x8A3890/0x8A66A8/0x8A6E3C/0x8A7F58/0x8A88E4/0x8A93B4 — same-band content identical);
   BPIOFFSET/TPC_OFFSET statics needle-match stock (0x89979A/0x8997A6/0x8994D4/0x8997B6/0x899D4A);
   ERF_RX/TX_PDATABASE + RF_IOBASE have ZERO stock hits (= the divergence).
4. **Record-level three-source join** (logs/04): all 43 EL1_MIPI EVENT LIDs + PA-CONFIG, with
   checksum-law verification per record; master law gone251==stockregen everywhere; stock's own
   records carry word0==3 rows (RX t7–t10, TX t1–t11, TPC t1–t11) that the real phone TOLERATES —
   the offending class is not stock-record content but the mis-bound synthesis (F4/F2).
5. **PA-CONFIG semantic diff** (logs/05): struct law resolved (el1_rf_public.h:824–905 +
   mml1_rf_global.h:252); per-target decode; band-list divergence pinned; content-diff DONE per
   the RX/TX_PDATABASE caution rule BEFORE the transfer decision.
6. **Package generator** (logs/06, evidence/package_a_initializers.c + package_a_init.json):
   literal stock-class initializers; reparse-roundtrip byte-exact PASS.
7. **Server source route** (scripts/p360_s07_apply_r260.py, server md5 389647cab019bf1145f67c0c75219be1):
   prestate gate 510fe234 → `.orig-360` backup (pristine) → 4-block replacement (285–302/404–548/
   551–667/669–686, CRLF preserved) → post md5 37d2720a + 11/11 postchecks.
   **Self-restore proven live**: the first apply run hit one over-broad postcheck, aborted rc=2 and
   restored the prestate md5-EXACT before the check was corrected and re-applied.
8. **FULL rebuild** (modem-ver-260/logs/make_new_r260.log): PERL5LIB env-only,
   `perl make.sh new HIAU LWG_DSDS_CUSTOM` → `Done.` ×1 + `Check DB result: 0` ×8 + zero
   fatal/Error1/Error2; tree cleanliness verified (only the intended file + build-internal
   auto-generated files newer than the patcher; lineage files untouched: lte_custom_mipi.c
   bc591ee4, nvram_data_items.c 41ffc3b6, nvram_editor_data_item.h 29a95085, nvram_el1def.c
   ffd18bbd, el1_rf_public.h 6396b4f3).
9. **Gate C proof**: fresh-ELF compiled-equality (sec 0.3) + payload delta classification
   (176 B / 6 clusters = 4 PA-CONFIG regions + 8 ts bytes) + container law
   (hdr64/tail236 donor-verbatim from FLASH-VERIFIED r253.img, @0x3C=8994188) + end-to-end md5
   pull verification (img/elf/mdbin all EXACT).
10. **offline_check_phase360.py** — Gate A (authenticity/compatibility, 7 checks), Gate B
    (structural health, 7 checks), Gate C (build confinement, 9 checks) = **23 PASS / 0 FAIL
    rc=0** (logs/offline_check_phase360.out.txt).

## 2. Server census for staged Packages B/C (design facts banked, no edits made)
- ALL per-band pointer arrays are token-paste macro-bound: `LTE_MIPI_RX_EVENT(BAND_INDICATOR1)` =
  `LTE_Band1_MIPI_RX_EVENT` (el1_rf_public.h:150–195). The families bound to BAND_INDICATOR1..14:
  LTE_MIPI_TX_DATA ×19 / RX_DATA ×19 / RSSI_GAIN_TABLE ×14 / RAMP_DATA ×14 / PA_OCT_LEVEL_DATA ×14 /
  TX_EVENT ×10 / TPC_EVENT ×10 / TPC_DATA ×10 / RX_EVENT ×10 / PA_SECTION_DATA ×10 / ET_VIN_LUT ×5.
- Band20 material census: RampData/RSSIGainTbl/PaOctLevData/EtVinLutData EXIST for Band20 (1 each);
  the 7 MIPI families have ZERO Band20 tables (Band17: 6 each, Band28: 6/4 each).
  => Package B (BAND_INDICATOR remap, lte_custom_rf.h:249–262) requires authoring
  ~19 LTE_Band20_MIPI_* tables; per-family content is recoverable from the stock-class records of
  each target slot (RX=t-EL37-class=Band1-class 48 B; TX=EL3K e3618dc3-class; TPC=EL4E a5c09242-class;
  RX_DATA=EL57; TX_DATA=EL5L; PA_SECTION=EL3Y) — byte-authorable, staged AFTER Package A's verdict.
- Package C: PA_TPC_SECTION EL3T..EL43 verno 002→003 (11 LIDs; stock's own regen wrote _003/_002
  split EL44–46) — the stock-class content ALREADY sits in the on-device _003 mirror files.

## 3. Residual unknowns / limits
- U-360-1: whether the NVRAM serve/regen actually flips to the new defaults on first boot
  (verno-001 serve-miss → regen law is mechanism-banked but the _000-vs-_001 stale-file precedence
  on THIS store has not been observed for PA-CONFIG; FLASH_CLEARANCE S1 is the consumption proof).
- U-360-2: EL4N–EL4Q BPIOFFSET absence benignity rests on the phase-357 NVD-SURVIVAL law (falsifier
  = any fault naming an orphan-class LID).
- U-360-3: the 3d67651d TPC_EVENT generation (live store, all-zero rows) provenance remains the
  open phase-359 Q3 item; Package A does not touch TPC_EVENT.

## 4. Verdict card for the r260 flash (PLAN sec 5)
See modem-ver-260/FLASH_CLEARANCE.txt — Limited PASS / FAIL / INCONCLUSIVE with the consumption
proof requirement (S1 stock-class PA-CONFIG record appearance post-boot).

## 5. Laws held
ZERO device contact; zero flashes; server access READ-ONLY except the single authorized source
file edit with .orig-360 backup + build; every claim cites tool output (logs/01–06 + checker +
server run logs); pairing law kept (stock DB 5353d505); no ephy validator edits; no stop-to-ask.
