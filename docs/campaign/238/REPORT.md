# REPORT — phase-320-r238-ephy-nop135 (BUILD, OPT-2 rank-2 named fix)

Claimed: 2026-11-09 (CLAIMED_phase320.txt first, guard-checked absent at claim time).
Dispatch: INBOX TOP 2026-11-09 16:3x HERMES DISPATCH (phase-319 ACCEPTED, latch LIVE on
r234 anchor stack; OPT-1 cold cycle unavailable, OPT-3 empty; NO-BOTTLENECK → OPT-2 build).
Base adjudicated by Hermes: r236 lineage (tree as left by the r236 build; adopted
ctx-gated initializer kept). My phase-319 T3 card supplied the fix + gates; this phase
executes it against the adjudicated r236 base.

## 0. Mechanism decision (my call, justified from my own decode)

**MECHANISM CHOSEN: post-pack payload byte-patch on copies of the FROZEN r236
artifacts. NO tree edit, NO rebuild, NO server contact.**

Justification:
1. **Decode**: the assert call site is a single `bl` to a PURE-REPORTER wrapper
   (`EPHY_ErrorCheck_TRx_Event_Type` @VA 0x1ec530, symtab-confirmed): `push {r0,r1,r2,lr}` /
   `adds r1,#1` / `movs r2,#0x87` (line 135) / `ldr r0/r1,[pc]` (strings) / `blx 0x3fab68`
   (kal_assert_fail_ext) / `pop {r1,r2,r3,pc}`. Nothing after the `bl` consumes a return
   value — execution reaches the loop tail at 0x1eb428 BY FALL-THROUGH regardless of
   whether the wrapper runs. Replacing the `bl` with `nop nop` (00bf00bf) is therefore
   semantically "the out-of-whitelist row is not reported; the 25-row x 12B walk
   continues" — exactly the OPT-2 tolerance semantics, with zero register/state
   coupling (loop counter r5 and row pointer r4 live in [sp]/r4 and are touched only by
   the untouched loop tail).
2. **Isolation vs obj-level edit**: a libephy.a object-level edit forces a full relink.
   The campaign's own gate history (phase-316: 628,870 diff bytes of pure linker
   re-layout between adjacent builds of this lineage) shows a rebuild cannot be assumed
   byte-reproducible, which would make gate G3 (diff confined to ONLY the 4 nop bytes
   vs r236.elf 4f0845b7 AND r236.img 9c6cb815) unverifiable. Post-pack on the frozen
   r236 artifacts guarantees G3 by construction: every non-site byte is bit-identical
   because it IS the r236 byte. This is the dispatch's first-listed mechanism option
   ("post-pack payload byte-patch").
3. **Tree cleanliness**: zero tree files touched — strictly stronger than the "single
   tree file" allowance; no `.orig-320` needed because no tree file was opened for edit.
   The adopted ctx-gated initializer (custom_imsi_thunk.c post-2f4fb1ea state) is
   carried by the byte-identical copy of r236.

**STOP RULE: NOT TRIGGERED.** Decode confirms base = r236 is correct for this fix: the
site bytes 01f084f8 are present and unpatched at a single context occurrence in BOTH
r236.elf and r236.img (G1 below; phase-319 t3a verified the same single occurrence on
r234.elf/r234.img — cross-build identity of the site), and the patch is isolated
(bl→nop nop; loop tail and wrapper byte-identical; no other site moves — G3 full-file
diff = exactly 4 bytes).

## 1. The site (first-party decode, r236.elf 4f0845b7, capstone 5.x Thumb)

```
mipi_sch_trx_subband_evt_data_configure_process @VA 0x1eb1d4 (symtab, size 0x2a4)
...
0x1eb41c: 0a9d  ldr  r5, [sp,#0x28]   ; row index (25-row walk, rows are 12B)
0x1eb41e: 2288  ldrh r2, [r4]         ; row word0 (elm/evt-type) — the checked field
0x1eb420: 0020  movs r0, #0           ; para0 = 0
0x1eb422: a9b2  uxth r1, r5           ; para1 = row idx (wrapper prints idx+1)
0x1eb424: 01f084f8  bl 0x1ec530       ; EPHY_ErrorCheck_TRx_Event_Type   <-- PATCH
0x1eb428: 099d  ldr  r5, [sp,#0x24]   ; loop tail (UNCHANGED by patch)
0x1eb42a: 0c34  adds r4, #0xc         ; row ptr += 12
0x1eb42c: 0135  adds r5, #1
0x1eb42e: 192d  cmp  r5, #0x19        ; 25 rows
0x1eb430: 0995  str  r5, [sp,#0x24]
0x1eb432: 7ff4f2ae bne.w 0x1eb21a     ; loop head
```

Coordinate layers (all three artifact conventions, empirically pinned):
- ELF file offset **0x1f3424** (PT_LOAD[0]: vaddr 0x0 / off 0x8000 → VA 0x1eb424)
- IMG file offset **0x1eb464** (= VA + 0x40: img = donor-r211k hdr64 + payload, payload
  offset == VA; phase-319/dispatch convention "payload 0x1eb464" is the img-file offset)
- payload mdbin offset **0x1eb424** (== VA; verified bytes match elf/img layers)

Patch: `01f084f8` (bl 0x1ec530) → `00bf00bf` (nop; nop). Mechanism of the latch per
phase-319 T1/T2: every MD life re-feeds row0 word0=3 (PA/TPC_SET class) → whitelist
{1,2} check fails → assert prints (CCCI1-DUMP x27 @ ~8s cadence, 81 lines/cycle) →
"ready to reset MD" → reload → repeat. Nopping the call severs the report; the walk
completes; no assert, no dump, no reload. The upstream event-table datum (runtime
base 0xF31C42C4+0x18*band, third source) stays as-is — tolerance, not cure — which is
why failure class (c) monitoring (3661119 returns) is part of the soak card.

## 2. Gates evidence (all in modem-ver-238/logs/)

| Gate | What was verified | Log |
|---|---|---|
| G1 | Byte presence at all four coordinate layers: r236.elf @0x1f3424 = 01f084f8 UNPATCHED; r236.img @0x1eb464 = 01f084f8 UNPATCHED; r238.elf pre-patch = 01f084f8 (pristine-copy proof: pre-patch md5s == frozen r236 md5s, EXACT all four); r238.img pre-patch = 01f084f8; post-patch r238.elf/r238.img @site = 00bf00bf; payload support layer both states | 01_copy_baseline_320.out.txt, 02_patch_320.out.txt, 03_gates_320.out.txt |
| G2 | Capstone decode of patched site: VA 0x1eb424/0x1eb426 = `00bf nop; nop`, NO bl remains; loop tail 0x1eb428..0x1eb480 (ldr/adds r4,#0xc/adds r5,#1/cmp #0x19/str/bne.w) instruction-IDENTICAL r236 vs r238 (25 instrs); pre-site window 0x1eb400..0x1eb424 IDENTICAL (17 instrs); wrapper @0x1ec530 (0x20B) byte-identical; containing-fn span 0x1eb1d4..0x1eb478 identical except the 4 site bytes; flashable img payload slice decodes nop at the site too | 03_gates_320.out.txt |
| G3 | Whole-file diffs: r238.elf vs r236.elf = EXACTLY 4 bytes @0x1f3424..27; r238.img vs r236.img = EXACTLY 4 bytes @0x1eb464..67; r238.payload vs r236.payload = EXACTLY 4 bytes @0x1eb424..27 | 03_gates_320.out.txt |
| G4 | Vector-pool/CCCI-DUMP classifier bytes identical elsewhere: assert filename string @elf 0x7044d0, checkname string @0x70454e, kal_assert_fail_ext @0x3fab68 (prologue + first 0x100B), assert_common region window @0x37c000..0x37c400 — all byte-identical; superset proof = G3 (every non-site byte of elf/img/payload identical). The observed vector-pool frame bytes (0x2A89/005173B3/CF/F7/15/700309F0/0010634C) are RUNTIME frame data; their static producers (this dump/assert path) are proven untouched | 03_gates_320.out.txt |
| G5 | offline_check_phase320.py re-run AFTER all writes (incl. STATUS append) — CHECKER-LAW; transcript logs/offline_check_phase320.out.txt | logs/ |
| G6 | SOAK PLAN declared (below) | this REPORT §4 |

Occurrence-census transparency (03 gates context, p1_occurrence_census.out.txt): the raw
byte pattern 01f084f8 occurs 5x in r236.elf (same count in img/payload); exactly ONE is
the assert call site (preceded by movs r0,#0 + uxth r1,r5 = `0020a9b2`, phase-319
contextual filter); the other 4 are unrelated byte coincidences elsewhere in the image
and remain untouched (G3 full-diff proves it).

Envelope law note: img hdr64/tail236 are the donor-r211k container constants
(r236_pack.py law: "hdr64 ... @0x3C = 8994188 CONSTANT, never patched"), proven
payload-content-independent by ≥4 distinct payloads booted under the same envelope
(r213-L7/r234/r236). G3 img-diff = 4 payload-region bytes proves hdr/tail untouched
relative to the thrice-booted r236 img.

## 3. Deliverables (modem-ver-238/)

| File | md5 | Note |
|---|---|---|
| r238.img | 1a3adf30e72a6c0ec0b5d89cff279122 | FLASH TARGET (9,001,304 B) |
| r238.elf | cabcae1c64561829063cb3e259380d9a | analysis twin, patched at 0x1f3424 |
| BPLGUInfoCustomAppSrcP_..._V24.r238 | 4ea3c50f785c701341e52cef82d3e60d | PAIRED HIAU DB = r236 DB byte-identical (7930708 B) |
| r238.payload.mdbin | 3ebf2258e9fe26746f27f2da6c8eb0c5 | payload support artifact (patched @0x1eb424) |
| logs/00_md5s.txt | — | frozen declaration (DELIVERABLE-FREEZE LAW) |

## 4. G6 — SOAK PLAN (Hermes executes flash + soak)

1. Pre-flash: re-hash r238.img (expect 1a3adf30...) + DB (expect 4ea3c50f...).
2. Flash BOTH img + DB (device currently r234 anchor img 03e1ce4a + DB 1f9b972d → the
   DB must be swapped back to the r236 pair 4ea3c50f to stay img-paired), file-level,
   staging md5 gate + on-/system readback md5 EXACT, capture armed BEFORE reboot.
3. **Window: boot through the CCCI onset window 70–430s; soak to 600s minimum (margin).**
4. SUCCESS signature (expected): ZERO type(5) `ephy_rf_error_check.c:135` asserts, ZERO
   CCCI1-DUMP lines (baseline on the latched device = 81 lines/cycle), ZERO
   "ready to reset MD" reload entries, md_s=1 stable on ttyC2 through the whole window,
   and for the first time UN-shadowed SIM fronts observable (plug-in/card-status/ICC/
   unsol events or the standing NOT_READY state advancing) — the card-detection/
   L4C-activation front (phase-317) resumes unmasked if SIM is still not ready.
5. Failure classes:
   - (a) loop persists (asserts/CCCI1-DUMP recur): wrong site or latch re-fed elsewhere
     → capture the new vector + STOP (rollback anchors below; no further patch builds).
   - (b) loop gone + SIM still NOT_READY: SIM fronts proceed standalone — NOT a
     regression (consistent with phase-315/317 lineage); continue the standing front.
   - (c) 3661119 returns: tolerance-patch class → rollback anchors.
6. Rollback anchors (unchanged): r234 03e1ce4a + 1f9b972d (on-device AND /sdcard);
   r236 9c6cb815 + 4ea3c50f one-swap on /sdcard; r228/r219 anchors LOCAL VERIFIED.

## 5. Checker disclosure (phase-307/317/319 precedent)

First run of 03_gates_320.py showed 1 FAIL = CHECKER ARTIFACT, not a fact failure: the
G2 img-slice decode printed only the first 6 instructions (0x1eb40c..0x1eb416, before
the site) and searched those for the nop; the site is the 9th instruction of the slice.
G1 layer-4 had already proven the img bytes patched (00bf00bf readback PASS). Fixed to
check the exact site line of the full decoded slice; re-run = ALL GATES PASS. Disclosure
recorded before the final CHECKER-LAW re-run.

## 6. Laws held

Zero device contact (no adb, phone untouched); never flash; zero tree/server writes;
every claim cites real tool output (logs/ in this folder; local capstone 5.x per
phase-317/318/319 precedent — REA MCP not required: the site decode is deterministic
and re-verified first-party twice); DELIVERABLE-FREEZE LAW (md5s declared once in
logs/00_md5s.txt, deliverables touched nothing after); STATUS DONE line via printf
leading newline.
