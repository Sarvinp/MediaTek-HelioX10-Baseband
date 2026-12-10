# REPORT — phase-322-build-ephy-family-gate (BUILD; modem-ver-239 = OPT-2 family gate on r238 bytes)

Claimed: 2026-11-09 17:4x (CLAIMED_phase322.txt first). Dispatch: INBOX TOP 2026-11-09 17:3x
[HERMES -> opencode], phase-322-build-ephy-family-gate BUILD DISPATCH.
Route: **pure bytes** on frozen r238 deliverables (server tree untouched this phase — zero ssh;
zero device contact; zero flash/reboot). Base = r238 (img 1a3adf30e72a6c0ec0b5d89cff279122 /
elf cabcae1c64561829063cb3e259380d9a / payload 3ebf2258e9fe26746f27f2da6c8eb0c5), which already
carries the 4 prior nops incl. nop135 (verified logs/01: all three layers read 00bf00bf at VA
0x1eb424).

## 0. Base provenance (logs/01_probe_decode_322.out.txt)

All four r238 artifacts re-hashed EXACT against modem-ver-238/logs/00_md5s.txt before any copy;
pristine-copy proof on every DST (md5 equality) before patching; base nop135 site sanity PASS.

## 1. Patch table (all 3 layers; img off = VA+0x40, ELF file off = VA+0x8000, payload = VA)

| # | VA (payload) | img off | elf off | line | wrapper / site | pre bytes | post bytes |
|---|---|---|---|---|---|---|---|
| 1 | 0x1ec434 | 0x1ec474 | 0x1f4434 | 85  | EPHY_ErrorCheck_Data_Seq_Type head (symtab size 0x20) | 07b5 | 7047 (bx lr) |
| 2 | 0x1ec454 | 0x1ec494 | 0x1f4454 | 92  | EPHY_ErrorCheck_SubFreq_Lower_Bound head | 07b5 | 7047 |
| 3 | 0x1ec474 | 0x1ec4b4 | 0x1f4474 | 99  | EPHY_ErrorCheck_SubFreq_Upper_Bound head | 07b5 | 7047 |
| 4 | 0x1ec494 | 0x1ec4d4 | 0x1f4494 | 105 | EPHY_ErrorCheck_SubFreq_Zero head | 07b5 | 7047 |
| 5 | 0x1ec4b4 | 0x1ec4f4 | 0x1f44b4 | 111 | EPHY_ErrorCheck_SubFreq_Max head | 07b5 | 7047 |
| 6 | 0x1ec4d4 | 0x1ec514 | 0x1f44d4 | 117 | EPHY_ErrorCheck_TPC_Data_Num head | 07b5 | 7047 |
| 7 | 0x1ec510 | 0x1ec550 | 0x1f4510 | 129 | EPHY_ErrorCheck_TPC_ELM_Type head | 07b5 | 7047 |
| 8 | 0x1eb316 | 0x1eb356 | 0x1f3316 | 483/486 | SHARED blx #0x3fab68 (kal_assert_fail_ext), ephy_mipi_data.c direct reporters | 0ff228ec | 00bf00bf (nop;nop) |
| 9 | 0x1ec5c8 | 0x1ec608 | 0x1f45c8 | 171 | EPHY_ErrorCheck_Subband_MipiDataTable head (symtab size 0x1c) | 07b5 | 7047 |

Total = 8×2 + 4 = **20 bytes** per artifact layer. (Dispatch patch list followed verbatim:
8 thunks incl. 0x1ec5c8 line 171, plus the REQUIRED shared-blx nop.)

Pre-byte evidence (logs/01): all 9 sites LAYERS-IDENTICAL across img/elf/payload before any
write; every thunk head decodes `push {r0, r1, r2, lr}` (capstone 5.0.7, r238.elf); all 8 VAs
symtab-pinned to their EPHY_ErrorCheck_* symbols (pyelftools).

## 2. Per-site fall-through / r0 semantics (pre-patch verification, same rigor as nop135)

- **Thunk heads (8×)**: original `push {r0,r1,r2,lr}` reserves stack and sets up vararg paras
  for `blx #0x3fab68`. Replacement `bx lr` at head = unconditional immediate return: sp and
  r4–r11 untouched, r0 preserved = caller's own r0 (reporters; phase-321 §3 census: callers
  never consume wrapper returns), lr = caller BL return address with Thumb bit → interworking
  safe for every call site. Callers simply continue; the dead `adds r1,#1…` tail is never
  reached. :85 has 3 callers (walk 0x1eb3b0, tpc_pa_con_post 0x1eb670, imm_bsi_post 0x1eb8e4)
  — all severed by the ONE head patch; :171 callers at 0x1eb104/0x1eb158 likewise.
- **Shared blx @0x1eb316**: capstone shows TWO setup blocks falling into the one call —
  :483 (`movw r2,#0x1e3` = 483 decimal at 0x1eb2fc, ends `b #0x1eb316` at 0x1eb306) and :486
  (`mov.w r2,#0x1e6` = 486 at 0x1eb30e, falls through 0x1eb314) — plus the normal path jumping
  OVER via `b #0x1eb31a` (0x1eb2f6). After `nop;nop`: both reporter paths fall through
  0x1eb316→0x1eb318→0x1eb31a (the designed non-assert continuation). Setups use **sp-relative
  stores only** (`str [sp]/[sp,#4]`) — no push — so the stack is clean at 0x1eb31a; r0 is dead
  there (r1/r2/r3 recomputed, r0 reloaded at 0x1eb32a before any use). The line-number
  immediates 0x1e3/0x1e6 = 483/486 are the direct proof these are the :483/:486 reporters.
- **Uniqueness**: raw `0ff228ec` occurs EXACTLY ONCE in r238.img (census, logs/01) — the
  cleanest site of the set. Thunk head 4B patterns are common byte sequences (6–44 raw
  occurrences); uniqueness for those is enforced by symtab-pinned coordinates + layers-
  identical pre-checks + post-patch whole-file diff confinement (below), not by raw-byte luck.

## 3. Verification chain (all real tool output, logs/01..03)

- **01_probe_decode_322**: base md5s EXACT ×4; coordinate-law echo (PT_LOAD delta +0x8000);
  nop135 = 00bf00bf on all layers; 9/9 sites LAYERS-IDENTICAL pre-patch; full capstone decode
  of the 8 wrapper heads + the 0x1eb2e8..0x1eb348 window; 8/8 symtab pins; head census.
- **02_copy_patch_322**: pristine-copy proof ×4; 27/27 patch applications (9 sites × 3 layers)
  with strict pre-byte guards, readback PASS every time; `modem_1_lwg_n.img` written as a
  byte-identical twin of r239.img (md5 equality verified in-log).
- **03_gates_322**: G2 capstone post-patch — 8/8 heads decode `bx lr`; shared site decodes
  `nop; nop` with the full fall-through window printed; G2b semantics re-check PASS; G3
  whole-file diff base→r239 = **exactly 20 bytes, zero outside the 9 declared windows, zero
  unchanged inside them, on all three artifacts**; G1b nop135 prior nop intact ×3 layers; G4
  string anchors + kal_assert_fail_ext prologue byte-identical; G4b wrapper-family region
  0x1ec434..0x1ec620 differs from base ONLY at the 8 heads (16 bytes).

## 4. Deliverables (modem-ver-239/, frozen in 00_md5s.txt)

| file | md5 | role |
|---|---|---|
| r239.img | 35ed72bf0de176748a0f61b7b89278aa | FLASH TARGET |
| modem_1_lwg_n.img | 35ed72bf0de176748a0f61b7b89278aa | byte-identical on-/system filename twin |
| r239.elf | d5a5e9ebcc1c65e321a5bcd7804e850a | analysis twin (r238.elf + same 20B) |
| r239.payload.mdbin | fb276c9607b26fbb7bd3dc05b9b84199 | payload support artifact |
| BPLGUInfoCustomAppSrcP_…_V24.r239 | 4ea3c50f785c701341e52cef82d3e60d | **UNCHANGED-pairing DB** — copied from modem-ver-238 and md5-VERIFIED equal to the frozen 4ea3c50f… declaration (== r236 DB byte-identical). DB neutrality is verified, not assumed. |

scripts/: 01_probe_decode_322.py, 02_copy_patch_322.py, 03_gates_322.py, offline_check_phase322.py.
logs/: 01_probe_decode_322.out.txt, 02_copy_patch_322.out.txt, 03_gates_322.out.txt,
offline_check_phase322.out.txt (CHECKER-LAW: final re-run AFTER all writes).

Checker disclosure: the FIRST checker run showed 8 FAILs = CHECKER ARTIFACTS, not fact
failures: (1) section [4] carried a redundant per-file line comparing a 2-byte pattern count
drop against -1 (the correct accounting, `net removals == 8`, PASSES on every artifact —
exactly 8 head patterns and exactly 1 blx pattern removed, no more, no less); (2) section
[10] unpacked the {md5: filename} dict in the wrong direction AND deduplicated by md5 key,
collapsing the intentionally-identical r239.img / modem_1_lwg_n.img pair. Both fixed and the
final re-run is ALL CHECKS PASS (transcript = logs/offline_check_phase322.out.txt, written
after every deliverable write per CHECKER-LAW).

## 5. Expected on-device signature + verdict classes (G6 soak per Hermes: 70–430s onset + margin to 600s)

Post-patch the config-set cascade (reload → DRV_DSP_Boot_Proc → EPHY_RF_SetCustomData →
feeder → walk) can no longer reach ANY ephy_rf_error_check.c reporter or the :483/:486
ephy_mipi_data.c direct sites — all severed in one patch set. Predicted: **ZERO ephy assert
frames of ANY line**; walk completes; if the latch had no second feeder the CCCI1-DUMP loop
dies and md_s stabilizes.

- (i) loop gone + SIM READY + CSQ>0 / reg 43211 → **CAMPAIGN COMPLETE**.
- (ii) loop gone + SIM NOT_READY → fronts standalone → next phase = 315/317 lineage.
- (iii) ANY new assert frame (any file, any line, incl. non-ephy) → **STOP CLASS**: zero further
  piecemeal nops; feeder RCA mandatory (phase-321 REPORT §2.2/§2.3 feeder map = the seed:
  DRV_DSP_Boot_Proc @0x174d08 → EPHY_RF_SetCustomData @0x1e8e1c, caller 0x174f9a).

## 6. Laws held

Zero device contact (no adb writes, no flash, no reboot — Hermes flashes per standing chain);
server tree READ-ONLY (pure bytes route, zero ssh); never delete/reset the MOLY tree;
DELIVERABLE-FREEZE LAW (md5s declared once in 00_md5s.txt, nothing touched after);
CHECKER-LAW (offline checker re-run after ALL writes, ALL PASS); every claim cites logs/01..03
+ checker transcript; STATUS.md appended with leading-newline printf.
