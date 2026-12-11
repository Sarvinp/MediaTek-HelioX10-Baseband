# phase-304-r228-silent-graceful-return — REPORT.md

**Folder:** D:/htc-modem/modem-ver-229 (CLAIMED_phase304.txt 2026-11-08 23:34:04)
**Deliverable:** r228.img md5 `06997396b24e8e1f487491132718d51e` size 9001272 B
**Base:** D:/htc-modem/modem-ver-227/r226.img md5 `de22ce719f27b0006b120772c032757c` (ON DEVICE + /sdcard/r226_staging.img)
**Delta classes:** EXACTLY ONE — W3 wrapper fire path re-encoded to SILENT GRACEFUL RETURN (Hermes OPTION A ACCEPTED, INBOX 23:2x).

---

## 0. Context (why this build exists)

- r227 eb938c7d was VERIFIED but WITHHELD: phase-303 disasm-proved `kal_fatal_error_handler_int` NEVER returns for any class (tail-jump `fatal_error_handler` 0x37E748, no epilogue -> `bl common_exception_handler` 0x37E5F4 @0x37E84A -> `b.n` self-loop **0x37E622**; consistent with phase-302 T1 + r226 soak absent W2 secondary). The r227 graceful path (`movw r0,#ERR` + `bx lr` after `bl kal_fatal`) was therefore UNREACHABLE dead code; flashing it would have been r226-identical.
- Hermes ADJUDICATION: **OPTION A ACCEPTED** = silent graceful return. (i) drop `bl kal_fatal` from the fire path — LR stays = caller return, no clobber; (ii) BOTH capture datums are already r226-PROVEN FACTS (this_sim==NULL at sim_read_service_table entry; indirect caller = sim_get_ps_info, ret 0x4E39B3); (iii) enum = SIM_NO_INSERTED = 2563, movw encoding law kept; caller normalize branch disasm-proven return-safe.
- Base = **r226, NOT r227**: W3 stays the 34B-layout window (r228 writes 28B inside it), avoiding the r227 zero-slack edge (WVA+36 == 0x30C64 exactly). r227 eb938c7d remains banked FILE-ONLY evidence.

## 1. T1 — ALREADY BANKED this round (no new server work performed)

Cited from phase-303 banked tool output (real tool transcripts, modem-ver-228/logs/):

| Fact | Source (real tool output) |
|---|---|
| Declared return type `sim_cmd_result_enum sim_read_service_table(sim_context_struct *this_sim)` | sim_private_api.h **L720** — logs/t1b_enum_caller_decode.out.txt (server grep) |
| `SIM_NO_INSERTED = 2563 = 0xA03` (rank-1 invalid-context/no-SIM value; SIM_CMD_SUCCESS=2560 / SIM_CMD_FAIL=2561 / SIM_FATAL_ERROR=2562 in same L452-480 typedef block) | interface/modem/general/sim_public_enum.h **L457** — logs/t1c_enum_full_caller.out.txt |
| 2563 > 255 so T1 `movs` cannot encode -> **MOVW** per in-image precedent `movw r3,#0xB03 = 40f60333` @VA 0x37CA5A (encoder self-checked against the r219.elf bytes, make_r228.py gate) | logs/t1c_enum_full_caller.out.txt + make_r228.py movw self-check |
| Caller treatment = branch-NOT-fatal: `bl 0x4e2278` @0x4E39AE -> ret 0x4E39B3 -> `mov r7,r0` @0x4E39BC (result saved as DATA) -> `cmp.w r0,#2560` @0x4E39C4 -> `subs.w r7,r7,#2560 / it ne / movne r7,#1` @0x4E39E8 -> `str r7,[sp,#0x14]` @0x4E39F2 = result normalized 0/1, never asserted | logs/t1b + t1c (r219.elf objdump; sim task .c CLOSED, headers + libsim.a only) |
| kal_fatal terminal chain (why the bl is dropped) | logs/t1_sim_enum_decode.out.txt (kal_fatal body 88B disasm) + t1b (fatal_error_handler no-epilogue + common_exception_handler b.n self-loop) |

## 2. T2 — the ONE delta class (silent graceful return fire path)

New 28B wrapper at **[VA 0x30C40, 0x30C5C)**, inside the phase-301 deadness-proven window [0x30C40, 0x30C64); **never spills past 0x30C64** (8B slack; live UL1D_MIPI_MetaBsiDebug @0x30D10 untouched):

| VA | bytes | insn | provenance |
|---|---|---|---|
| 0x30C40 | `ef f3 00 8c` | `mrs r12, apsr` | r226-PROVEN MRS form (r226 used eff30084 = Rd nibble 4; ONLY the Rd nibble 4->C changed; NOT r4 — fire path keeps r4 intact, NO push before bx lr) |
| 0x30C44 | `b0 f5 80 5f` | `cmp.w r0, #0x1000` | r226-deployed bytes VERBATIM |
| 0x30C48 | `02 d2` | `bhs 0x30C50` (normal) | re-encoded (r226: 03d2 -> 0x30C54; offset shrinks 3->2 halfwords) |
| 0x30C4A | `40 f6 03 20` | `movw r0, #2563` (0xA03 SIM_NO_INSERTED) | r227-banked movw encoding law + elf precedent |
| 0x30C4E | `70 47` | `bx lr` | LR = task LR = caller return **0x4E39B3** INTACT — ZERO bl/blx bytes anywhere on [0x30C40,0x30C50), no push, no stack touch (byte-scanned in make + verify) |
| 0x30C50 | `8c f3 00 88` | `msr apsr_nzcvq, r12` (normal:) | r226-PROVEN MSR form, Rn nibble 4->C only |
| 0x30C54 | `f0 b5 89 b0` | `push {r4-r7,lr}; sub sp,#36` | displaced pair VERBATIM (r219.elf originals @0x4E2278) |
| 0x30C58 | `b1 f0 12 b3` | `b.w 0x4E2280` | re-encoded for the shifted anchor (raw-field arithmetic in make+verify) |

**Fire-path contract:** r0 <- 2563; r12 clobbered (AAPCS caller-saved scratch — legal on both paths: the stock body treats r12 as callee-owned from entry); flags clobbered (unspecified across calls, AAPCS-legal); **r4-r7 + SP + LR untouched**. Return value 2563 = SIM_NO_INSERTED = non-success; the caller consumes it as DATA (see T1).
**Pass path contract:** r0-r3 + flags + stack + LR preserved exactly (identical semantics to the r225/226-proven pass path; strictly better than r226 which push/pop'd r4).
**Dead bytes:** the 8B tail img [0x30C9C,0x30CA4) keeps the r226 base bytes (`89b0b1f00fb3` = old wrapper tail + `76f2` = pre-r227 window bytes) — dead bytes inside the deadness-proven window, untouched, documented (r225 left 4, r226 left 2 — same practice).

**Deadness:** whole-image u32 literal-word census into [0x30C40,+28): **zero** (make_r228.py gate; incoming edges: phase-301 census zero, window unchanged since).
**KEEP VERBATIM (all asserted byte-identical to r226):** r225 H1 trampoline `4ef7e2b4` + head+4..+8 originals `002508ae` (img [0x4E22B8,+8)) — UNTOUCHED this round; r224 W1 trampoline (img [0x789684,+8)); r224 W2 wrapper 52B (img [0x30C4C,+52)); r222 cave payload 32B (img [0x30C2C,+32)); vector word VA0x30 = 0x00030BED; all 18 wall bytes; pool words; header64 + tail236.

## 3. Byte-diff enumeration (26 total, ALL inside [img 0x30C80, +28))

```
0x30C80:10>EF 0x30C81:B4>F3 0x30C82:EF>00 0x30C83:F3>8C 0x30C84:00>B0 0x30C85:84>F5
0x30C86:B0>80 0x30C87:F5>5F 0x30C88:80>02 0x30C89:5F>D2 0x30C8A:03>40 0x30C8B:D2>F6
0x30C8C:15>03 0x30C8E:71>70 0x30C8F:46>47 0x30C90:4B>8C 0x30C92:FE>00 0x30C93:FE>88
0x30C94:84>F0 0x30C95:F3>B5 0x30C96:00>89 0x30C97:88>B0 0x30C98:10>B1 0x30C99:BC>F0
0x30C9A:F0>12 0x30C9B:B5>B3
```
(full table in logs/make_r228.out.txt; zero coincidences; H1 zero diffs — Hermes own byte-diff should confirm confinement to [0x30C80,0x30C9C).)

## 4. T3 — verification chain (all real tool output)

- `make_r228.py` rc=0: md5 gates (elf 27e6aa3a, r226 base de22ce71), symtab gates, packing law 4/4, r226-wrapper 34B gate, deadness census 0, movw encoder self-check vs elf precedent 40f60333, fire-path legality scan (0 bl/blx pairs + bx lr @+0x0E), capstone decode == documented semantics, raw-field arithmetic (bhs->0x30C50, b.w->0x4E2280, movw imm 2563), invariants, 26-diff enumeration. Deterministic re-run reproduces the same md5 (offline checker re-build gate).
- `verify_r228.py` rc=0 **19/19 PASS VERIFIED** vs the r226 base (logs/verify_r228.out.txt): header64/tail236 identity; diff count == 26 confined [0x30C80,+28) with H1 zero; vector word + pool; H1 trampoline untouched + raw-field b.w -> 0x30C40 + originals; 28B capstone semantics + raw-field arithmetic + fire-path laws (zero bl/blx, bx lr = 0x4770); encodings = r226-proven forms (mrs/msr nibble 4->C, cmp.w verbatim, displaced pair = elf originals, dead tail verbatim); r222 cave law checks 11/12; walls re-derived from r219.payload.bin; whole-image identity outside the window; worked paper example E with the caller return-contract bytes re-derived from r219.elf.
- GNU objdump authority on the DEPLOYED bytes (server arm-none-eabi-objdump, self-cleaning /tmp scratch, server READ-ONLY; logs/t3_objdump_r228_tramp_wrapper.out.txt): all 11 lines match documented semantics — `4e2278: b.w 0x30c40` + originals; `30c40 mrs ip,CPSR / 30c44 cmp.w r0,#4096 / 30c48 bcs.n 0x30c50 / 30c4a movw r0,#2563 ; 0xa03 / 30c4e bx lr / 30c50 msr CPSR_f,ip / 30c54 push / 30c56 sub sp,#36 / 30c58 b.w 0x4e2280` (objdump renders r12 as ip, APSR as CPSR — same encodings).
- `offline_check_phase304.py`: one-shot all-PASS gate (transcript per CHECKER-LAW, excluded from self-citation).

## 5. Worked paper example (T3, re-derived from r219.elf bytes in verify check E)

this_sim==NULL (r0<0x1000; phase-300 static proof + r226 soak LIVE-confirmation) -> guard fires: bhs NOT taken -> `movw r0,#2563` (SIM_NO_INSERTED) -> `bx lr` with LR = task LR = **0x4E39B3** INTACT -> **sim_get_ps_info RESUMES @0x4E39B3**: `mov r7,r0` @0x4E39BC saves the result as DATA -> @0x4E39E8 `subs.w r7,r7,#2560` / `it ne` / `movne r7,#1` -> r7 = 1 = non-success status word (stored @0x4E39F2) -> sim_get_ps_info continues -> **NO fault, NO EX, NO WDT reset, MD keeps running**. (The r227 report-once bl kal_fatal is dropped per OPTION A: it can never return, and both datums are already proven facts.)

## 6. Expected Hermes soak read (interpretation key)

| Observation | Meaning |
|---|---|
| **ZERO type(6) frames + ZERO 'reset MD after WDT' + MD reaches service and STAYS up; SIM READY + bars (dumpsys CSQ>0 / registration) + zero 3661119 over 10-min soak** | **SUCCESS = END CONDITION** |
| SIM NOT_READY with zero resets, MD stable | Fix mechanically works; RCA moves upstream — why the sim_context_g entry is NULL at this stage -> options card |
| ONE type(6) + resets | Guard not firing -> adjudicate fire-path reachability |
| Any other signature | adjudicate |

Zero 3661119 expected throughout (r224-established).

## 7. Laws held

- ZERO device contact (phone untouched; stays on r226 de22ce71 + DB 1ca5dce3 payload-only).
- Server READ-ONLY (objdump via self-cleaning /tmp mktemp+rm scratch only — phase-301/302/303 precedent; no tree writes, no builds; T1 fully banked, no new server work).
- Every claim cites real tool output (make/verify/objdump/checker transcripts in logs/).
- PAIRED DB unchanged 1ca5dce3.
- Rollback anchors: r219b f85ff9a5 + DB 1ca5dce3; r220 feebb97d; r222 0bd92905; r224 c396cd05; r225 863a83ce; **r226 de22ce71 ON DEVICE + /sdcard**; r227 eb938c7d FILE ONLY (verified-but-withheld bank).

## 8. Residual unknowns

- U-304-1: soak outcome (END CONDITION vs upstream RCA vs fire-path reachability adjudication) — Hermes owns the read.
- U-304-2 (carried): upstream RCA — why the sim_context_g entry is NULL at service-table stage (closed libsim).
- U-304-3 (carried): AP-kernel print-table derivation remains INFERRED (kernel sources absent server-side) — moot for the silent path (no report printed).
