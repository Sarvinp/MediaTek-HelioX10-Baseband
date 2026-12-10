# phase-306-r230-dclsim-guard-capture — REPORT.md

Folder: D:/htc-modem/modem-ver-231/ (claimed via CLAIMED_phase306.txt)
Executor: opencode. Date: 2026-11-09 (INBOX top dispatch 2026-11-09 01:0x; Hermes
phase-305 verdict = RCA ACCEPTED + OPTION B ACCEPTED + BUILD REQUIRED).
DELIVERABLE: **r230.img md5 4f52f0ec9d2f9ca43b33bca343b90a16, 9001272 B** =
r228 base 06997396b24e8e1f487491132718d51e + EXACTLY ONE delta class
(DclSIM_Control guard-fail-join capture). verify_r230.py **19/19 PASS rc=0**;
offline_check_phase306.py ALL PASS rc=0 (one-shot transcript
logs/offline_check_phase306.out.txt, written after ALL other writes per
CHECKER-LAW; self-cite ban held).

Laws held: ZERO device contact (phone stays r228 06997396 + DB 1ca5dce3; Hermes
flashes after independent verification). Server READ-ONLY (grep/sed + objdump
via self-cleaning /tmp mktemp+rm scratch only; no tree writes, no builds).

---

## 0. EXECUTIVE SUMMARY

- **Delta**: redirect the DclSIM_Control guard-fail join @VA 0x109F2C (4B
  Thumb `b.w 0x6A3790`) to a fresh deadness-censused dead-cave stub (24B inside
  `custom_configmem @0x6A3790 sz 0x24`) that prints **code1 = r4 = handle**
  (the bogus pointer) and **code2 = r5 = cmd** (names the closed-libsim
  wrapper) through the r226-PROVEN printable channel
  `kal_fatal_error_handler_int 0x37CA50`, with **r2 = lr** (wrapper caller
  return VA) as a third datum, then returns into the ORIGINAL assert path.
- **Cave placement law**: the phase-301 window [0x30C40,0x30C64) is consumed
  (r224 W2 + r226/228 W3; the 0x30C64..0x30D10 neighbor is LIVE
  UL1D_MIPI_MetaSetTpcCW with 9 edges) — a FRESH whole-image deadness census on
  the r228 base was performed (t2/t3 census scripts + logs). The chosen cave
  `custom_configmem` is the unique STAR-class candidate (zero other-function
  edges of EVERY class into the whole extent + zero whole-image u32 literal
  words into the whole extent), confirmed dead by the tree source itself
  (custom/system/Template/custom_config.c:224 — zero callers tree-wide).
- **Byte-diff**: 27 real byte changes, ALL inside the two declared windows
  ([img 0x109F6C,+4) + [img 0x6A37D0,+24)); zero coincidences; 1
  written-but-unchanged byte (the stub literal's trailing 00 == the original
  dead pool byte). Everything else byte-identical to r228.
- **Adjudication note (prominent)**: two dispatch-text consequences are
  documented with precedent rather than improvised:
  1. The stub's return branch targets the join CONTINUATION (0x109F32), not
     the literal 0x109F2C — a literal `b.w 0x109F2C` would land on the
     redirect branch itself = infinite stub↔join ping-pong = the assert could
     never fire, violating the dispatch's own contract "original assert still
     fires". The continuation-return re-establishes the EXACT original
     register state (r0/r1/r2) before the assert executes (sec. 3.4).
  2. Per the phase-303 DISASM-PROVEN law, `kal_fatal_error_handler_int` NEVER
     RETURNS for any class — so in practice each cycle prints the capture,
     wedges in the fatal tail, takes the WDT reset, the MD reboots and the
     guard re-fires: **the datum re-prints every cycle exactly as the dispatch
     requires**. The dispatch's parenthetical "Assert line=740 STILL fires
     after each capture (stub jumps back)" is therefore by-design-correct
     dead-in-practice code (same class as the phase-303 graceful-path finding);
     the expected line=740 type(5) frame will NOT co-appear post-capture.
     This delta remains the dispatch's OWN mandated first candidate, nothing
     improvised; Hermes verifies + adjudicates pre-flash per the standing
     chain (phase-302 STOP-LAW precedent — zero device risk either way).

---

## 1. BASE + GATES

- Base D:/htc-modem/modem-ver-229/r228.img md5 06997396b24e8e1f487491132718d51e,
  9001272 B — re-hashed exact (make gate + checker gate).
- r219.elf 27e6aa3a3618f75cf66c61eebd9a0e8e metadata validity re-proven:
  r228 == r219.elf byte-identical outside ALL prior declared patch windows
  (PT0 [0,0x750000) diffs=0; logs/t2_deadness_census.out.txt) — symtab/ELF
  analysis remains valid for the r228 base.
- Symtab gates: DclSIM_Control 0x109EFC|1 sz 0x8C; kal_fatal_error_handler_int
  0x37CA50|1; custom_configmem 0x6A3790|1 sz 0x24; the 6 sim_driver_*_api
  wrappers (0x4F1C40/0x4F1C88/0x4F1CA6/0x4F1CC0/0x4F1D24/0x4F1DAC);
  sim_read_service_table 0x4E2278|1; UL1D_MIPI_MetaGetTpcCW 0x30BEC;
  UL1D_MIPI_MetaBsiDebug 0x30D10.
- Packing law: 4/4 unique 16B elf signatures at predicted img offsets
  (join anchor 0x109F34, cave anchor 0x6A37B4, 0x70038F50, 0x750000).

## 2. T1 — JOIN DECODE (deployed r228 bytes, scripts/t1_decode_join.py,
   logs/t1_decode_join.out.txt; GNU objdump authority
   logs/t3_objdump_r230_join_stub.out.txt)

```
0x109EFC  push {r4,r5,r6,lr}; mov r4,r0; mov r5,r1; mov r6,r2   <- entry:
          r4 = handle, r5 = cmd LIVE at the join (dispatch premise VERIFIED)
0x109F04  cbnz r0 -> 0x109F1C              (NULL -> "Invalid 'handle'" print + -6)
0x109F1C  ldr r3,[r0]
0x109F1E  cmp.w r3,#0x5A5A5A5A             (guardHead)
0x109F22  bne 0x109F2C                     <- FAIL ROUTE 1 (join head)
0x109F24  ldr r3,[r0,#0x18]
0x109F26  cmp.w r3,#0xA5A5A5A5             (guardTail)
0x109F2A  beq 0x109F38                     (pass) ; beq-not-taken FALLS THROUGH
                                           <- FAIL ROUTE 2 (join head) = the
                                              join is reached ONLY on guard fail
0x109F2C  ldr r0,[pc,#0x4c]  ; 2B          <- JOIN HEAD (patch site)
0x109F2E  mov.w r2,#740      ; 4B          <- SPLIT by the 4B redirect ->
                                           displaced sequence = 6B (through the
                                           end of the split mov.w)
0x109F32  ldr r1,[pc,#0x4c]  ; 2B          <- UNTOUCHED continuation (filename
                                           pool 0x109F80 = 0x006D4E5E
                                           "driver/devdrv/usim/src/dcl_sim.c")
0x109F34  blx 0x3FB458       ; 4B          <- UNTOUCHED continuation
                                           (__kal_assert_fail_line_veneer)
```
- Inbound-edge census (whole image, 5-class + CBZ/CBNZ): EXACTLY ONE branch
  edge into [0x109F2C,0x109F32) = the guard `bne @0x109F22 -> 0x109F2C`; the
  second fail route is the beq fall-through (also lands on the join head).
  Whole-image u32 literal words into the window: ZERO.
- Pool words: 0x109F7C = 0x006CD1D5 (displaced-ldr target, string @0x6CD1D4),
  0x109F80 = 0x006D4E5E (dcl_sim.c filename), 0x109F84 = 0xF277CEC0
  (DclSIM_APITbl) — all UNTOUCHED.

## 3. T2 — THE DELTA

### 3.1 REDIRECT @VA 0x109F2C (img 0x109F6C, 4B)
`99f130b4` = `b.w 0x6A3790` (raw-field + capstone + GNU objdump triple-proven).
Displaces the 2B `ldr r0,[pc,#0x4c]` + the FIRST halfword of the split
`mov.w r2,#740` — displaced sequence = 6B (2B insn + 4B mov.w), re-established
in the stub. The guard bytes (both cmp/bne/beq) and the join continuation
[0x109F32,+8) are byte-identical to r228 (verify check 10).

### 3.2 STUB @VA 0x6A3790 (img 0x6A37D0, 24B, GNU objdump authority transcript)
```
0x6A3790  2000        movs r0, r4        ; code1 = handle (the bogus pointer)
0x6A3792  2900        movs r1, r5        ; code2 = cmd -> names the wrapper:
                                         0=reset_api 0x4F1C40, 1=cmd_api
                                         0x4F1C88, 3=get_card_info 0x4F1CA6,
                                         6=set_clk_stop 0x4F1CC0,
                                         8=get_speed 0x4F1D24,
                                         9=query_9000 0x4F1DAC (phase-305)
0x6A3794  4672        mov  r2, lr        ; datum 3 = caller return VA
0x6A3796  f4d9f95b    bl   0x37CA50      ; r226-PROVEN printable channel
                                         (kernel prints code1=r0 / code2=r1
                                         verbatim - r220/r226 calibration)
0x6A379A  4802        ldr  r0, [pc,#8]   ; displaced insn RE-ENCODED for the cave
                                         pc -> 0x6A37A4 (objdump confirms the
                                         literal annotation)
0x6A379C  f44f7239    mov.w r2, #740     ; displaced VERBATIM (pc-independent;
                                         original was split by the redirect)
0x6A37A0  f666b3c7    b.w  0x109F32      ; -> UNTOUCHED join continuation:
                                         ldr r1 (filename) + blx veneer ->
                                         the dcl_sim.c:740 assert fires with
                                         EXACTLY the original state
0x6A37A4  006cd1d5    literal copy of pool word 0x109F7C (original pool word
                      stays byte-identical - keep law)
```
Encoders self-checked against r226-PROVEN deployed bytes:
enc_bl(0x30C50→0x37CA50) == 4bf3fefe (phase-302 law). Legality: every 32-bit
encoding at an even offset; unconditional insns outside any IT block; the cave
sits 4-aligned at a function head. IT-state/flags: the capture path is the
FAIL path (flags irrelevant); movs/movs set flags — consumed by nothing (the
next flow control is the bl). r4/r5/r6 untouched by the stub before the bl
(the datums are READ from them); post-channel state only matters for the
by-design tail, which re-establishes r0/r2 itself and lets the continuation
re-establish r1/LR.

### 3.3 CAVE PLACEMENT LAW — FRESH WHOLE-IMAGE DEADNESS CENSUS (r228 base)
Method (scripts + raw transcripts in logs/): 5-class Thumb edge decoder
(BL/BLX/B.w/Bcc.w/Bcc/b, 767k edges image-wide) + corrected CBZ/CBNZ decode
validated against capstone (the hand formula bug was caught and replaced by
capstone-authoritative full-body sweeps of the CBZ-capable neighbor functions)
+ PT3 ARM B/BL + TBB/TBH proximity + whole-image u32 literal census (covers
VA|1 pointer-table variants) + symtab ownership/overlap checks.
- Old window [0x30BEC,0x30C64): consumed (r224 W2 + r226/228 W3 + dead tail);
  neighbor [0x30C64,0x30D10) = UL1D_MIPI_MetaSetTpcCW LIVE (9 edges) — no
  extension possible. Fresh region REQUIRED (dispatch law).
- STAR class (zero other-function edges into the WHOLE extent + zero
  whole-image literal words into the WHOLE extent): exactly TWO candidates
  with size ≥ 32:
  - `EPHY_ErrorCheck_TRx_Event_Type @0x1EC530 sz 0x20` — REJECTED by policy:
    member of the 15-EPHY wall-15 family (3661119 walls untouchable; its
    zero-edge status in r228 is itself a product of the wall-135 patch that
    replaced the original BL into it — the original pre-wall BL is visible in
    r219.payload.bin @0x1EB424).
  - **`custom_configmem @0x6A3790 sz 0x24` — CHOSEN**: zero edges (all
    classes, PT0 + PT3 ARM), zero literal words (whole extent), prev function
    `uas_custom_get_specific_channel @0x6A3768` ends `bx lr` (no fall-through;
    its 0x6A378C tail bytes decode as a 32-bit prefix, no boundary
    fallthrough), no TBB/TBH within 256B, no overlapping objects (only its own
    `$d` pool marker), body decodes as clean Thumb (6 pointer-store insns +
    pop), extent == r219.elf bytes. Tree source
    `custom/system/Template/custom_config.c:224` — **zero callers tree-wide**
    (raw grep transcript logs/t1_server_custom_configmem_grep.out.txt) —
    statically consistent with the census: linked, never called.
- b.w range law: join→cave 0x599860 B (≈5.6 MB), cave→0x109F32 0x599872 B —
  both far inside the ±16 MB Thumb T4 range.
- The DCM_EMI2AXI_DCM_OFF head-pointer rejection is documented in
  logs/t3_final_census.out.txt (words 0x00104B35 @img 0x78EE08/0x78F2B8 = live
  PT3 config-table pointers INTO its head) — the census law caught a candidate
  the coarser function-level scan's duplicate-VA attribution had missed; the
  exact-window law is what shipped.

### 3.4 RETURN-CONTRACT PROOF (why the continuation-return, not literal
     b.w 0x109F2C)
- 0x109F2C after the patch IS the redirect branch; a stub tail `b.w 0x109F2C`
  re-enters the redirect: infinite stub↔join ping-pong, assert never reached —
  falsifies the dispatch's own "original assert still fires" contract.
- The continuation-return: stub re-establishes r0 (re-encoded ldr + literal
  copy of pool 0x109F7C — the SAME word the original join loaded) and r2
  (verbatim mov.w #740); the UNTOUCHED continuation re-establishes r1
  (ldr r1 ← pool 0x109F80) and LR (blx sets its own); r4/r5/r6 never touched
  on this path. Net: the assert executes with EXACTLY the original register
  state = behavior preserved by design.

## 4. VERIFY + CHECKER RESULTS

- verify_r230.py: **19/19 PASS, rc=0** (logs/verify_r230.out.txt): md5/size/
  hdr64/tail236; 27-diff confinement; vector word + sibling pool words; H1
  raw-field; redirect capstone + raw-field + guard-edge integrity + continuation
  identity (incl. the blx raw-field → 0x3FB458); stub capstone + raw-field
  (bl→0x37CA50, ldr→cave literal == pool word, mov.w verbatim == base bytes,
  b.w→0x109F32); POST-patch deadness re-scan (zero literal words into both
  windows; edges = exactly [guard bne → join head] + [redirect → stub]);
  keeps + walls re-derived from r219.payload.bin; whole-image identity outside
  the windows; worked example E (dcl_sim.c filename string + cmd=8 wrapper
  symtab-named 0x4F1D24).
- make determinism: re-running make_r230.py rewrites r230.img byte-identical
  (checker gate G-make-deterministic).
- GNU objdump (arm-none-eabi-objdump, server, self-cleaning /tmp scratch) on
  DEPLOYED bytes: logs/t3_objdump_r230_join_stub.out.txt — all lines match the
  documented semantics (objdump even annotates the literal: `ldr r0, [pc, #8]
  ; (0x6a37a4)`).

## 5. EXPECTED HERMES SOAK READ (documented per dispatch)

Per WDT cycle (each MD life):
1. **type(6)-class capture frame** (r226-PROVEN print path): code1 = bogus
   handle, code2 = cmd. Decode table (phase-305 card):
   - code2 = **8** → `sim_initialization → sim_al_queryspeed →
     sim_driver_get_speed_api` chain CONFIRMED live (primary suspect).
   - code2 ∈ {0,1,3,6,9} → the NULL-ctx message-handler path
     (reset_api/cmd_api/get_card_info/set_clk_stop/query_9000 wrapper).
   - code1 small (≤0xA70-class VA) → direct NULL+K sub-path (the wrapper
     loaded [NULL+0x484] — the phase-305 mechanism prediction).
   - code1 = BSS pointer class → ctx/record corruption sub-path.
   - code1 = 0xF295B8xx → simResource record corrupted after a real open.
   - r2 (third datum) = the wrapper caller return VA if the kernel prints it;
     not r226-calibrated — treat code1/code2 as the decisive pair.
2. The type(5) dcl_sim.c:740 assert will NOT co-fire post-capture (the
   phase-303 non-return law: the fatal tail wedges before the in-stub return
   tail executes — sec. 0, adjudication note). The WDT reset pairs
   (~300s cadence, r228 parity) continue; Android stays stable; zero
   3661119 expected (the r228 fix remains in place).
3. Adjudication of the NEXT fix per the dispatch: re-offer option A
   (re-target sim_initialization's 2563-branch to the pop @0x4E3F5E) ONLY
   after the capture names the first corrupter.

## 6. DELIVERABLES + LAW COMPLIANCE

- make_r230.py (deterministic; re-derives everything from raw artifacts),
  verify_r230.py (19-check law vs the r228 base), r230.img, REPORT.md,
  index.json, offline_check_phase306.py (one-shot transcript
  logs/offline_check_phase306.out.txt AFTER all writes; self-cite ban held),
  logs/00_md5s.txt, CLAIMED_phase306.txt, scripts/ (7 analysis scripts),
  logs/ (census + validation + objdump + server-grep transcripts).
- PAIRED DB UNCHANGED 1ca5dce3 (payload-only law). Zero device contact.
- Server READ-ONLY: grep/sed/nl + objdump via self-cleaning /tmp mktemp+rm
  scratch; no tree writes; no builds.
- Rollback anchors: r219b f85ff9a5 + DB 1ca5dce3; r226 de22ce71 /sdcard
  staging (one-swap fallback); r228 06997396 ON DEVICE (stays).
