# REPORT.md — phase-345-cw-table-transplant-prep (INBOX 2026-11-10 15:5x dispatch)

**Completion takeover of the orphaned `phase-345-cw-restore` delivery.** Claimed 2026-11-10 16:2x
(STATUS.md, leading-newline; guard-check result recorded inline). ZERO device contact, ZERO flashes,
ZERO tree writes, ZERO rebuilds by this instance. Phone untouched; flash = Hermes per standing law.

## 0. Collision adjudication (why a takeover)

- Guard-check found a prior phase-345 line: `phase-345-cw-restore` CLAIMED 16:0x (USER FULL-AUTO
  direct dispatch) + PROGRESS 16:1x — a sibling instance running the same R1 root-fix line from a
  dispatch that predates the 15:5x INBOX entry (its claim notes "INBOX top = phase-344 amendment").
- Live state at claim time (16:24 local): server FULL rebuild **already COMPLETED**
  (`/root/r247_new.log` "Done." gate at 2026-11-11 00:20:08 UTC; zero make/perl processes), tree edit
  **already applied** (lte_custom_mipi.c `a70eb62e` → `bc591ee4`, `.orig-345` backup, 12 htc345
  markers), local `modem-ver-247/` **incomplete** (only DB pair + FLASH_CLEARANCE with 3 unfilled
  `[TBD-BY-BUILD]` md5s + PATCH-MANIFEST; missing img/payload/elf/00_md5s/REPORT; sibling silent
  since 16:20:26 local, no DONE line) = sibling orphaned mid-delivery.
- Adjudication per NO-BOTTLENECK + campaign-goal law: complete the DELIVERY + VERIFICATION only.
  No competing build line was started (a second rebuild or tree edit would have violated tree safety).

## 1. Dispatch item (1) — zeroed CW table source definitions (located + verified)

- File: `custom/modem/el1_rf/MT6795_LTE_MT6169_CUSTOM/lte_custom_mipi.c` (server tree
  `/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24`).
- Active blocks behind guard `IS_MIPI_FRONT_END_ENABLE` (line 65): LTE_MIPI_INITIAL_CW @66,
  LTE_MIPI_SLEEP_CW @74; duplicates Set1 @3657/3665, Set2 @6199/6207; ASM_ISOLATION_DATA @2030
  (+Set1 5580, Set2 7968) — ASM already stock-identical, untouched.
- Binary anchors (r245.elf symtab, sibling logs/01): LTE_MIPI_INITIAL_CW VA 0xF279AED0 (60B),
  LTE_MIPI_SLEEP_CW VA 0xF2794480 (60B), LTE_MIPI_ASM_ISOLATION_DATA VA 0xF27A8380 (40B); 20-byte
  row format {elm,port,seq,usid,addr,pad,data u32,wait u32}; terminator word0==0xFFFF only.
- Edit (12 row lines across the 6 INITIAL/SLEEP blocks): generic PORT0+PORT1/USID0 broadcast rows →
  stock HTC-flavor rows (ASM/PORT1/USID0 + ANT(elm=2)/PORT1/USID7), data words 0x38/0xB8 unchanged.
- **This phase's server-side integrity verification (read-only):** md5sum current
  `lte_custom_mipi.c` = `bc591ee4d42421ca1ac870091a142abc` EXACT vs PATCH-MANIFEST post_md5;
  `.orig-345` = `a70eb62e8fc7536938a3c9782e578d56` EXACT vs pre_md5; `grep -c htc345` = 12.

## 2. Dispatch item (2) — legal server-side transplant references, ranked (file+offset evidence)

Row-signature scan (`scripts/ref_scan_server_v2.py`, run on server, exact 16-byte signatures,
expected offsets from the sibling's stock decode):

| rank | reference | md5 / size | stock rows @img offset (unique hits) | verdict |
|---|---|---|---|---|
| 1 | `/root/mtk-backup-20260927/stock_modem_1_lwg_n.img` | `60ec997cf1af01ede6270801b902f33c` / 9248164B | INITIAL row1 @0x8A8174, row2(ANT/USID7) @0x8A8188, SLEEP row1 @0x8AA6FC, row2 @0x8AA710, ASM @0x8A4394 — all count=1 | **COMPLETE legal reference** |
| 2 | `/root/MediaTek-HelioX10-Baseband/modem_1_lwg_n.img` | `60ec997cf1af01ede6270801b902f33c` / 9248164B | same offsets, count=1 each | byte-identical duplicate of rank 1 |
| 3 | `/root/MediaTek-HelioX10-Baseband/custom_modem_stitched.img` | `a00179c37f4afc41c8a8fdb98ff2354e` / 9248164B | carries the same stock rows at the same offsets PLUS generic-era rows elsewhere | secondary/legacy stitched artifact |

Ranking verdict: **a complete legal server-side reference EXISTS** (rank 1; rank 2 corroborates).
The sibling's ground truth (Windows-side `stock_verified_20261021/modem_1_lwg_n.img`, md5
`60ec997c...`) is byte-identical to the server-side copies — same md5, same row offsets — so the
transplanted rows are corroborated SERVER-SIDE with file+offset evidence. No rows were invented;
every row is byte-cited (row1 `01 00 03 00 02 00 00 00 1c 00 00 00 38|b8 ...`, row2 `02 00 03 00
02 00 07 00 1c 00 00 00 38|b8 ...`, ASM `01 00 03 00 02 00 0b 00 00 00 00 00 7f ...`).
ASM_ISOLATION_DATA was already stock-identical (0x8A4394 = ours) and was NOT edited — correct.

## 3. Dispatch item (3) — build decision + delivery completion

**Decision: GO** (complete legal reference exists) — and the FULL source rebuild was already
executed by the sibling before the orphaning: `PERL5LIB="$PWD:$PWD/tools/perl" perl make.sh new`,
log gate `Done.` 2026-11-11 00:20:08 UTC, `Check DB result: 0`, cmm generation OK, zero non-benign
errors (transcript copied to `r247_new.log`).

Delivered to `D:/htc-modem/modem-ver-247/` (md5s in `00_md5s.txt`):

| artifact | md5 | size |
|---|---|---|
| r247.img | `3186e3c5b0767d9f2db19634aee850a6` | 9001400B |
| r247.payload.mdbin | `8e8b48e26699211157f15a80553f7044` | 9001100B |
| r247.elf | `db68844b4ae723684c0290c4891e3a46` | 14814272B |
| BPLGUInfoCustomAppSrcP_...V24.r247 (PAIRED DB) | `fb94cf1e6a8802ebad848dcab016ac2a` | 7930734B (byte-identical campaign pair, re-verified) |

- Fresh outputs fetched from `build/MT6795_HIAU/LWG_DSDS_CUSTOM/bin/`
  (`MT6795_HIAU_MDBIN_PCB01_MT6795_S00.elf` 14814272B + `...MOLY_LR9_W1423_MD_LWTG_MP_V24.bin`
  9001100B, mtimes 00:19:57-00:19:59 UTC — post-edit build).
- Container law: r247.img = donor hdr64 (r245.img `81c8ff83`, @0x3C = 8994188 donor-verbatim,
  asserted) + fresh payload + donor tail236 (packer `scripts/pack_r247_img.py` in the phase folder).
- r247 carries NO binary lineage patches (no :387 nop / walk cave / :529 retarget / 23-row
  transplant / DFSR cave) — single-variable source law per phase-344 strategy verdict.
- FLASH_CLEARANCE.txt: all `[TBD-BY-BUILD]` filled (grep `[TBD` = 0); FLASH-0644 + COLD-reboot +
  STOP rules + EXPECTED SIGNATURE sections present; rollback anchors r206b `cbddd922` + stock HTW
  DB `5353d505`; ONSET >= 600s; emdlogger disarmed; PAIR LAW img+DB.

## 4. Verification gates

`offline_check_phase345.py` (sibling-authored, run post-completion): G0 artifact presence, G1
pins + DB pair, G2 fresh-symtab CW tables == stock bytes (INITIAL/SLEEP/Set1/Set2/ASM x3 layers),
G3 container laws (hdr64+payload+tail236, SSSS magic, @0x3C=8994188, payload embedded @64 EXACT),
G4 table bytes in payload+img at fresh-ELF-derived offsets, G5 armed-assert source-only law,
G6 md5-table truth, G7 zero-device-scan. Result recorded in
`phase-345-cw-restore/logs/offline_check_phase345.out.txt` — required **ALL-PASS 0 FAIL rc=0**.

## 5. Hermes flash instruction

Flash `r247.img` `3186e3c5b0767d9f2db19634aee850a6` + PAIRED DB `fb94cf1e6a8802ebad848dcab016ac2a`
per FLASH_CLEARANCE.txt (FLASH-0644 first gate, COLD reboot, ONSET >= 600s, STOP rules S1-S6,
rollback anchors r206b + stock HTW DB). An R1 delivery takes flash priority over the live T4-B
capture life per the 15:5x dispatch. Expected verdict shape per DESIGN sec 7: FIXED = zero
:387/:529 + RF init progresses; NOT-FIXED classes are banked RCA data (S2/S3/S4), each STOP.

## 6. Residual notes

- The sibling's `phase-345-cw-restore/` analysis folder is untouched (evidence provenance).
- Server `/tmp/ref_scan_server.py`, `/tmp/ref_scan_v2.py` are this phase's read-only scanner copies.
- No folder writes outside `phase-345-cw-table-transplant-prep/` and `modem-ver-247/` completion.
