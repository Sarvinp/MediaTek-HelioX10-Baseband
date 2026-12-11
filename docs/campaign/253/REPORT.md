# modem-ver-253 / phase-358-build-r253 REPORT

Phase: 358-build-r253 (2026-11-11). Executing round for AUTHORIZED build r253 per
`phase-357-structural-alignment-design/alignment_spec_r253.md` (md5 c649a7dc07a42bdcc4e17439af50258c,
re-verified this session) section 3 EXACTLY — BOTH edits, nothing else.
LAWS honored: SSH BatchMode only; ZERO device contact; never flash; minimal server edits with
.orig-357 backups FIRST; r251 build/packaging law; no tree deletion/reset.

## 1. Patch execution (spec §3)

### P1 — nvram_data_items.c revert to .orig-353 byte-exact
- Backup FIRST: `custom/service/nvram/nvram_data_items.c.orig-357` = pre-edit state,
  md5 **6851a072e534c62f85f667407dbf73b6** (57 AUTO_RECOVER lines, r252 lineage) — VERIFIED.
- Revert = copy of `.orig-353` (md5 **41ffc3b6646430ff85bd68f498440bd8**, 0 AUTO_RECOVER lines).
- Post-revert md5 = **41ffc3b6646430ff85bd68f498440bd8** (law match, byte-exact).
- Source diff vs .orig-357 = 57 change blocks (`NVRAM_ATTR_MULTIPLE,` →
  `NVRAM_ATTR_MULTIPLE | NVRAM_ATTR_AUTO_RECOVER,` reversed); 228 `diff` output lines =
  57 blocks x 4 lines of `diff` formatting (header + `<` + `---` + `>`); post state 0
  AUTO_RECOVER occurrences (server `grep -c` = 0).
- Line count 11751 → 11751 (equal to .orig-353, as law).

### P2 — nvram_editor_data_item.h verno-only 000→002 at :1357-:1360
- Backup FIRST: `interface/service/nvram/nvram_editor_data_item.h.orig-357` = pre-edit state,
  md5 **16101389abbf41c506cbd88ace5aa0ef** — VERIFIED.
- Exactly 4 macro lines changed, each `"000"` → `"002"` (NVRAM_EF_L1_MIPI_CTRL_TABLE_*_LID_VERNO):
  - :1357 GSM850, :1358 GSM900, :1359 DCS1800, :1360 PCS1900 — per spec §3/§6.
- Post header md5 = **29a950851f6ad497cbdf58baaed3f87b** (size unchanged 271290 B; line count 9749 unchanged).
- `diff -u` +4/-4 lines, every changed line a LID_VERNO macro, non-verno lines = 0.
- BYTE-COUNT DISCLOSURE (first-party measurement): the source-level delta is **4 bytes**
  (one byte per verno literal — the 3rd char `'0'→'2'` of each `"000"`; file offsets
  18899/18966/19033/19100). The INBOX/spec phrasing "exactly 8 bytes changed" is NOT met
  at source level as written; the compiled-binary ltable delta (B1) is likewise **4 bytes**
  (one per site). No 8-byte construct exists under this edit; the sites, lines, macros and
  direction are exactly per spec §3 P2, nothing else changed. Disclosed verbatim for
  adjudication; B1 is the decisive binary gate and PASSES (below).

### Server post-state census (read-only, after build)
| file | md5 |
|---|---|
| nvram_data_items.c (post-P1) | 41ffc3b6646430ff85bd68f498440bd8 |
| nvram_data_items.c.orig-353 | 41ffc3b6646430ff85bd68f498440bd8 |
| nvram_data_items.c.orig-357 | 6851a072e534c62f85f667407dbf73b6 |
| nvram_editor_data_item.h (post-P2) | 29a950851f6ad497cbdf58baaed3f87b |
| nvram_editor_data_item.h.orig-357 | 16101389abbf41c506cbd88ace5aa0ef |
| lte_custom_mipi.c (lineage) | bc591ee4d42421ca1ac870091a142abc |
| nvram_interface.c (lineage) | 9631101c742f5b38badfb66dad2f5e23 |
| nvram_el1def.c (lineage) | ffd18bbda0494908c5b00e714ff88a5a |
| libephy.a (lineage, pristine) | a64961ae577b566b9b4d3903604c4894 |
- Tree cleanliness: `find custom interface service modem -newer /tmp/r253_build_start` (excluding
  build/) = EMPTY → zero tree writes beyond the two patched files (both written pre-launch).

## 2. Build (r251 law)

- Command: `PERL5LIB="$PWD:$PWD/tools/perl" perl make.sh new HIAU LWG_DSDS_CUSTOM`
  (env-only law), nohup, log `/tmp/r253_new.log` → pulled as `logs/make_new_r253.log`
  (131505 B, md5 d876e47b14487c1e57ca24d7c710995d; server md5 identical end-to-end).
- Gates (final, completed log):
  - `^Done.` x **1**; `Check DB result: 0` x **8** (DBCheck 0 x8 gate) ✓
  - `fatal error` 0; `Error 1` 0; `Error 2` 0 ✓
  - nvram component rebuilt: "Building nvram" + "libnvram.a is updated" ✓
- Outputs: payload bin 9001100 B md5 **e1a4ea64ce2459beb3ce7ff9a6dd34ef**;
  ELF 14814272 B md5 **bb2140a4cd308e6b31a95bbadce0cc92** (server md5 == pulled md5).
- BRING-UP DISCLOSURE: first poll run used grep pattern `perl make.sh new` which misses the
  actual `/bin/bash make.sh new` wrapper → poll falsely reported FINISHED mid-build and read
  the gates on an incomplete log (Done=0/DB=4). Detected immediately (gate values + log tail
  mid-Cgen), process confirmed alive (pid 2638269), pattern fixed to `make.sh new`, gates
  re-read on the completed log. No abort law was violated; final gates above are from the
  finished build. No tree state was touched by the misread.

## 3. Packaging (r251 container law)

- Donor envelope = FLASH-VERIFIED `modem-ver-251/r251.img`: hdr64 verbatim + 236 B trailer
  verbatim; `@0x3C = 8994188` (unchanged, byte-exact self-check PASS).
- Fresh MDBIN payload 9001100 B spliced: `modem_1_lwg_n.img` = hdr + payload + tail =
  **9001400 B**, md5 **89b2bfebde6ddc37cffd41f23bb02444**.
- DB PAIR = STOCK HTW `5353d505bee56ff8e70e47a8fd96d09f` (7973673 B), copied unchanged
  from the verified r252 stock pair; per-build DB (dhl/database BPLGUInfo 7930731 B) NOT shipped.

## 4. Binary proof obligations B1–B4 (offline, pre-flash; all vs r251 payload/elf 4bee39c3-class baseline)

### B1 — ltable region delta vs r251 payload = EXACTLY the 4 verno constant sites — **PASS**
- Total payload delta r251→r253 = **10 bytes**, fully classified, zero unclassified:
  - **4 verno bytes**: 0x87B245 (MT3K), 0x87B265 (MT3M), 0x87B285 (MT3O), 0x87B2A5 (MT3Q) —
    each the tail byte of the verno literal immediately following its record name, inside the
    0x20-stride ltable band (0x87A000–0x87C000); `'0'→'2'` each ("000"→"002"). Exactly the
    obligated sites/class.
  - **6 timestamp digits** in the two fixed build-time strings at 0x878Exx / 0x8957xx
    (`2026/11/11 03:53` → `2026/11/11 13:26`) — banked class (r252 law showed the same two
    string sites 0x878EA4/A7 + 0x8957A4/A7; digit positions shift with actual build time).

### B2 — 57 EL attr bytes identical r253-vs-r251 — **PASS** (designed checkpoint: no STOP)
- Attr-site map derived first-party from the banked r251↔r252 delta: 61 bytes = 57 attr sites
  (each 0x00→0x80 in r252) + 4 ts digits — matches the phase-353 banked map exactly.
- r253 at all 57 sites: **zero delta vs r251**; all hold **0x00** (r251-lineage state);
  **zero 0x8000 bits** → AUTO_RECOVER was NOT compiled into ltable attrs → the r252 lineage
  ltable assumption holds → NO STOP. P1 revert is binary-proven.

### B3 — ELF diff confined to constants classes + timestamps — **PASS**
- ELF delta: **7 bytes** in 6 runs: 4 verno bytes (each adjacent to its MT3K/M/O/Q name in the
  ELF ltable image, 0x8A4171/91/B1/D1, stride 0x20) + 3 timestamp digits (0x89B163/66/67,
  digit-class). Zero other bytes.

### B4 — checker rc=0 — **PASS**
- `offline_check_phase358.py`: deliverables, md5 identities, make-log gates, packaging
  container law, B1/B2/B3 re-derivation, spec patch-list consistency, S1–S7 restatement →
  ALL PASS, exit code 0 (transcript `logs/02_checker_final.txt`).

## 5. EXPECTED SIGNATURES S1–S7 (verdict law for Hermes flash window; restated per spec §4)

Baseline: device at anchors r206b cbddd922 + stock DB 5353d505; verdict capture ≥600 s uptime.

- **S1 EL-quiet**: EL31_000 == 16155c32…, EL30_000 == 13cae8e6…, EL49_000 == a5c09242…
  (EL families untouched by r253; any EL md5 change = STOP).
- **S2 restore-branch ZERO**: no nvram_io.c:2818 frame, no NVM_RestoreFromFiles_OneFile /
  Restore Fail line, no NEW assert family → violation = immediate ABORT, restore prestate,
  no iteration.
- **S3 MT3K-SERVE (the experiment's purpose)**: MT3K_002/MT3M_002/MT3O_002/MT3Q_002 md5s
  UNCHANGED (ef85e1fa / 10f7872e / 1d20c1dc / c7fd390c); any fsd/AllMap/behavior delta
  consistent with 2G MIPI ctrl now served from factory rows; MT3*_000 become dormant orphans.
- **S4 untouched classes**: MT77_000 (f2f0ddf9), MT80_004 (406818a9), MT80_016 (44c84bca),
  MT79_001 (ee46d7da), MT3S_001 md5-class unchanged or runtime-advanced per phase-352 law.
- **S5 fatal-quiet**: :135/:387/:529 unchanged-or-zero vs r251-A class; **3661119 ZERO
  expected** (r251 lineage proved zero-fatal-full-life); md_s=4 expected.
- **SUCCESS (END CONDITION)**: md_s=4 stable + SIM READY + signal bars + zero 3661119 +
  zero assert families. Partial outcomes adjudicated by Hermes per S1–S5.
- **S6 rollback**: full per-file prestate md5 inventory before any write; rollback =
  byte-exact restore + COLD reboot + md5-verify; anchors r206b cbddd922 + DB 5353d505.
- **S7 tooling**: chmod 644 on every dd-written /system file (phase-356 law); atomic flash
  chain; Hermes-only flashing after md5 verification.

STOP rules (spec §5): S2-abort on any new assert family / restore-branch frame; S1-violation
on any EL md5 drift; mask-reading law (single-frame zero needs content signature + assert
change); one-variable law (no iterating by adding edits); NO flash without sandbox/prestate
gates; NO raw-partition writes; AUTO_RECOVER never re-enters without a validated S0-passing
content source.

## 6. Deliverables (modem-ver-253/)

| file | size | md5 |
|---|---|---|
| modem_1_lwg_n.img | 9001400 | 89b2bfebde6ddc37cffd41f23bb02444 |
| BPLGUInfoCustomAppSrcP_MT6795_S00_1_1506V24P59_2508_1112_HTW_1_lwg_n.stock (PAIR, stock 5353d505) | 7973673 | 5353d505bee56ff8e70e47a8fd96d09f |
| r253.payload.mdbin | 9001100 | e1a4ea64ce2459beb3ce7ff9a6dd34ef |
| r253.elf | 14814272 | bb2140a4cd308e6b31a95bbadce0cc92 |
| logs/make_new_r253.log | 131505 | d876e47b14487c1e57ca24d7c710995d |
| offline_check_phase358.py | — | see 00_md5s.txt (rc=0) |
| scripts/ (build script, edit pipeline, packaging, B-checks, pre/post-state) | — | see 00_md5s.txt |
| 00_md5s.txt | — | see 00_md5s.txt |

## 7. Flash authorization (Hermes)

- Flash `modem_1_lwg_n.img` **89b2bfebde6ddc37cffd41f23bb02444** + PAIR stock DB
  **5353d505bee56ff8e70e47a8fd96d09f** by EXACT md5, after sandbox/prestate gates
  (chmod 644 law), then verdict per S1–S7 at ≥600 s.
- B2 anomaly checkpoint: NOT TRIGGERED (zero attr delta; no STOP).
- Device untouched by opencode this phase: ZERO adb/fastboot/serial contact.

## 8. Residuals / disclosures

1. Source-level P2 delta = 4 bytes (1/v site); INBOX "8 bytes" phrasing unmet as written —
   sites/macros/direction exactly per spec; binary ltable delta likewise 4 bytes. Disclosed
   in §1; adjudication belongs to Hermes.
2. Poll-script bring-up disclosure (§2): one mid-build gate misread from grep-pattern miss;
   corrected; final gates from completed log; no state impact.
3. Build completed ~95 s after launch (incremental "new" mode); DbgInfo timestamp
   2026_11_11_13_26 corroborates.
