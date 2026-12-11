# REPORT.md — phase-303-r227-nullctx-graceful-return

Folder: D:/htc-modem/modem-ver-228/ (CLAIMED_phase303.txt first, per house law)
Date: 2026-11-08 — executor: opencode (zai/glm-5.3-flash)
Dispatch: INBOX 2026-11-08 22:4x TOP (verdict phase-302/r226 = PRINTABLE CAPTURE
DECISIVE, caller NAMED sim_get_ps_info 0x4E39B3; dispatch phase-303-r227-nullctx-graceful-return)

## Deliverable

| artifact | md5 | size |
|---|---|---|
| **r227.img** | **eb938c7d4617c5e6b15377ccd7c87081** | 9001272 B |
| base r226.img (ON DEVICE + /sdcard/r226_staging.img) | de22ce719f27b0006b120772c032757c | 9001272 B |
| PAIRED DB | **1ca5dce3 — UNCHANGED (payload-only law)** | — |

EXACTLY ONE new delta class on the r226 base: the W3 wrapper grows 34 B →
**36 B** (exact fit, WVA+36 == 0x30C64, zero slack, no spill) implementing the
DISPATCHED report-once-then-graceful-return fire path.

## ADJUDICATION NOTE (read before flashing — dispatch premise falsified by fresh disasm)

The dispatch premise *"bl kal_fatal 0x37CA50 (report prints once, class-21
RETURNS - r226-proven)"* is **FALSIFIED**: kal_fatal_error_handler_int does NOT
return control for ANY class — re-verified this round end-to-end on r219.elf
bytes with GNU objdump (`logs/t1_sim_enum_decode.out.txt`,
`logs/t1b_enum_caller_decode.out.txt`):

```
kal_fatal_error_handler_int 0x37CA50 (sz 88):
  37ca98  pop {r3,r4,r5,lr}          ; caller LR restored
  37ca9c  b.w 0x37e748               ; TAIL-JUMP fatal_error_handler (sz 292)
fatal_error_handler 0x37E748:
  ...  bl SwitchWDT 0x37E408 / KickWDT 0x37E0F8 / ex_init_step_logging ...
  37e82c  bl nested_exception_handler 0x37E53C   (only when log_count>1)
  37e84a  bl common_exception_handler 0x37E5F4   ; r0=1
  37e84e  nop                            ; NO FUNCTION EPILOGUE (no pop/bx path;
                                         ; fallthrough = literal pool)
common_exception_handler 0x37E5F4 (sz 48):
  37e618  movs r0,#206 ; bl 0x519ad8 ; bl 0x519df0
  37e622  b.n 0x37e622          ; INFINITE SELF-LOOP — never returns
```

Supporting facts: (a) `INT_ExceptionSwitchSP 0x517340` DOES return via `bx lr`
both paths (it only switches SP — the non-return comes solely from the fatal
tail); (b) EMPIRICAL r226 soak (Hermes verdict): the W2 secondary frame — which
would appear if control returned through r226's post-bl continuation into the
body — NEVER appeared.

**CONSEQUENCES for the dispatched r227 mechanism:**
1. The fire path behaves EXACTLY as r226's: type(6) prints once (code1=21,
   code2=0x4E39B3=5126579, datum now soak-proven to name sim_get_ps_info), then
   the MD exception framework + reset-after-WDT cycle. The `movw r0,#0xa03 /
   bx lr` graceful path is **UNREACHABLE dead code**.
2. Latent defect (documented, unreachable): even IF control returned, the `bl`
   clobbers LR (LR←0x30C53|1), so `bx lr` would loop at the `movw` — the
   original caller return 0x4E39B3 is unrecoverable after the bl without saving
   it (e.g. `mov lr,r1`, since r1 already holds the task LR datum).
3. The dispatch's stated EFFECT ("MD keeps running; caller receives the enum
   error and branches") therefore CANNOT materialize with the dispatched
   candidate as written; expected soak read = **r226-identical**.

**RESOLUTION (r226 house precedent)**: the r226 STOP-law adjudication note
pattern — build delivered as the dispatch's OWN first candidate (legal encoding,
zero improvisation of the patch DESIGN), with this note; **Hermes independently
verifies + adjudicates BEFORE any flash per the standing chain** (proven r226:
"if it rules otherwise, r226.img is simply withheld"). **RECOMMENDATION:
WITHHOLD r227.img + adjudicate the OPTIONS CARD below** — flashing it burns a
cycle for zero new information (observable = r226).

## T1 — error return value + caller treatment + terminal chain

Server READ-ONLY greps (172.16.150.217, BatchMode ssh) + r219.elf disasm.
Transcripts: `logs/t1_sim_enum_decode.out.txt`, `logs/t1b_enum_caller_decode.out.txt`,
`logs/t1c_enum_full_caller.out.txt`.

**A. Declared return type — SOURCE-CITED**: `modem/sim/include/sim_private_api.h`
**L720**: `extern sim_cmd_result_enum sim_read_service_table(sim_context_struct *this_sim);`
(exactly the dispatch-cited line; L722 sibling `usim_read_service_table`).

**B. The enum — SOURCE-CITED**: `interface/modem/general/sim_public_enum.h`
**L452-480** (`typedef enum { ... } sim_cmd_result_enum;`):
```
SIM_CMD_SUCCESS        = 2560   (L454)
SIM_CMD_FAIL           = 2561   (L455)
SIM_FATAL_ERROR        = 2562   (L456)
SIM_NO_INSERTED        = 2563   (L457)
SIM_CHV_NOT_INIT=2564 ... SIM_WRONG_INSTRUCTION_CLASS = 2583 (L479)
```
No explicit "invalid parameter/context" member exists. **Candidates ranked**:
1. **SIM_NO_INSERTED = 2563 = 0xA03** — CHOSEN: the no-SIM member; this_sim==NULL
   IS the no-SIM-context condition; caller-side normalize-vs-2560 branch handles
   it identically to any non-success.
2. SIM_CMD_FAIL = 2561 — generic non-success fallback (safe, less specific).
3. SIM_FATAL_ERROR = 2562 — semantically wrong (the value we are suppressing).
Encoding law: 2563 > 255 so T1 `movs` cannot encode it; used **MOVW** per the
in-image precedent `movw r3,#0xB03` = `40f6 0333` @VA 0x37CA5A (kal_fatal body;
encoder self-check in make_r227.py asserts equality against the elf bytes).

**C. Caller treatment of a non-success return — DISASM-PROVEN (the real sibling-
callsite evidence; sim task .c sources are CLOSED — `modem/sim` ships only
headers + `mtk_rel/LCSH6795_LWT_L/LWG/lib/libsim.a`, `find modem/sim -name "*.c"`
empty, `logs/t1b_enum_caller_decode.out.txt`)**: the r226-soak-NAMED caller
`sim_get_ps_info` 0x4E3911|1 (sz 1332, closed libsim.a per phase-300):
```
4e39ac  mov r0, r4            ; this_sim
4e39ae  bl 0x4e2278           ; sim_read_service_table  (via H1 trampoline, r225+)
4e39b2  add.w r1, sp, #53     ; <- RETURN VA 0x4E39B2|1 = 0x4E39B3 = 5126579
4e39bc  mov r7, r0            ; RESULT SAVED — execution continues normally
4e39c0  bl 0x4e3110           ; next call
4e39c4  cmp.w r0, #2560       ; vs SIM_CMD_SUCCESS
4e39c8  beq.n 0x4e39e8        ; BRANCHES — no assert, no fatal
4e39e8  subs.w r7, r7, #2560  ; normalize first result: ==SUCCESS ? 0 : 1
4e39ec  it ne / movne r7,#1 ; str r7,[sp,#20]   ; status word consumed as data
```
The return value is COMPARED AND NORMALIZED (0/1 status), never asserted —
**this is what makes the graceful return caller-safe**. (If control ever reached
it, r0=2563 flows into exactly this branch-on-it logic.)

**D. Terminal chain — see ADJUDICATION NOTE** (triple-proven: kal_fatal tail-jump
+ fatal_error_handler no-epilogue + common_exception_handler `b.n` self-loop
0x37E622; PLUS r226 soak empirical).

## T2 — the delta (W3 wrapper 34 B → 36 B)

Window [VA 0x30C40, 0x30C64) = 36 B (phase-301 deadness-proven; re-run this
round: 0 whole-image u32 literal words point into the window); new wrapper
**exactly 36 B**, ends at 0x30C64 — **zero slack, no spill** (live
UL1D_MIPI_MetaBsiDebug @0x30D10 untouched). H1 trampoline UNTOUCHED this round.

**Exact layout** (deployed bytes, GNU objdump authority
`logs/t3_objdump_r227_tramp_wrapper.out.txt`; objdump renders r12 as 'ip', APSR
as CPSR, BCS==BHS — same encodings):
```
30c40: f3ef 8c00  mrs   ip(r12), CPSR(apsr)   <- flags -> SCRATCH r12; NO push,
                                                    NO r4: the fire path must keep
                                                    r4 + SP + LR intact for the
                                                    caller (dispatch law: "no push
                                                    before the branch on the fire
                                                    path"); r12 = AAPCS caller-saved
30c44: f5b0 5f80  cmp.w r0, #0x1000
30c48: d206       bcs.n(bhs) 0x30c58            ; normal label
30c4a: 2015       movs  r0, #21                 ; code1 = 21 = r224/226-proven
                                                 printable class
30c4c: 4671       mov   r1, lr                  ; code2 = task LR (indirect caller;
                                                 r226 soak: 0x4E39B3 = sim_get_ps_info)
30c4e: f34b feff  bl 0x37ca50                   ; kal_fatal: report prints ONCE,
                                                 then DISASM-PROVEN never returns
30c52: f640 2003  movw  r0, #2563 (0xa03)         ; T1 enum ERR = SIM_NO_INSERTED
30c56: 4770       bx lr                          ; graceful return (UNREACHABLE —
                                                 adjudication note; latent: bl
                                                 clobbered LR -> would loop here)
30c58: f38c 8800  msr CPSR_f(apsr_nzcvq), ip(r12) ; normal: flags restored (pass
                                                 contract, r226-proven form, Rd 4->C)
30c5c: b5f0       push {r4, r5, r6, r7, lr}      ; displaced pair, VERBATIM (elf)
30c5e: b089       sub sp, #36
30c60: f0b1 b30e  b.w 0x4e2280                   ; original entry+8
```

- **Legality**: movs/movw/bx lr are unconditional, NOT inside any IT block (the
  preceding insn is a plain conditional branch); all 32-bit encodings at even
  offsets (0x04/0x0E/0x12/0x18/0x20); MRS/MSR are the r226 SOAK-PROVEN
  instructions with only the Rd/Rn nibble 4→C (objdump authority above; capstone
  renders both — note capstone prints `mrs ip, apsr` for the r12 form).
- **Deviations from the literal candidate text (both mandated, both documented)**:
  (1) flag roundtrip ADDED via r12 — the literal candidate omitted mrs/msr, which
  would break the r225/r226-proven pass contract (cmp.w clobbers NZCV); the r4
  form of r226 cannot be reused because the fire path now returns to the caller
  (r4 must stay intact + no push before bx lr). (2) `movs r0,#ERR` → `movw` —
  T1's mandated enum value 2563 is 11 bits and cannot encode in 2 bytes; MOVW
  per the in-image precedent. Both are encoding-law consequences, not design
  changes: the instruction SEQUENCE is the dispatch's own first candidate.
- **Fit law**: 36 == 36 (WVA+36 == 0x30C64 exactly). The +2B extension
  (img 0x30CA2..0x30CA3, r226-untouched bytes `76 f2`) lies inside the same
  phase-301 dead window.
- **Pass path**: semantically identical to the r226-proven pass path — r0-r3
  untouched, flags MRS/MSR roundtrip, stack untouched, LR untouched, r4 never
  touched (strictly stronger than r226's push/pop), r12 clobbered = AAPCS-legal
  scratch on both paths.

## Byte-diff enumeration (36 total, ALL inside the declared W3 window)

- W3 [img 0x30C80, +36): 36 differing bytes, ZERO old==new coincidences. Full
  per-byte enumeration in `logs/make_r227.out.txt`.
- H1 [0x4E22B8,+8): **ZERO diffs** — trampoline 4ef7e2b4 + originals 002508ae
  byte-identical to r226 (H1 MUST be untouched this round: held).
- Everything else byte-identical to r226 (header64, tail236, vector word 0x30 =
  0x00030BED, r222 cave payload 32 B, r224 W1 8 B @img 0x789684, r224 W2 52 B
  @img 0x30C4C, all 18 wall bytes 135/15EPHY/387/529, pool words).

## T3 — verification

- `verify_r227.py`: **ALL 19 checks PASS, rc=0, VERIFIED** (0/0b/0c constants +
  packing law + windows, 1 md5, 2 size, 3/4 header/tail, 5/6 diff law + H1-zero,
  7/8 vector + pool, 9 H1 untouched + raw-field b.w, 10/10b wrapper NEW 36B
  semantics + raw-field + displaced/pass encodings, 11/12 r222 cave law, 13
  walls re-derived, 14 whole-image identity + keeps incl. H1, E worked example
  with caller-contract bytes re-derived from r219.elf).
- `offline_check_phase303.py`: one-shot all-PASS gate (md5 chain, deterministic
  re-build, verify re-run, T1 transcript facts, deployed-bytes objdump authority,
  REPORT adjudication-note presence).
- GNU objdump authority on the DEPLOYED bytes: `logs/t3_objdump_r227_tramp_wrapper.out.txt`
  (all 12 instructions match the documented semantics incl. the bx lr return path).
- Worked paper example (dispatch chain, check E): fire (this_sim==NULL,
  phase-300+soak-proven) → type(6) prints once code1=21 code2=5126579 →
  [dispatch model] kal_fatal returns → r0=2563 → bx lr → sim_get_ps_info
  continues (r0 vs SIM_CMD_SUCCESS=2560 → normalized 0/1 — caller bytes
  re-derived: `mov r7,r0` @0x4E39BC, `subs.w r7,r7,#2560/it ne/movne r7,#1`
  @0x4E39E8) → **[disasm-proven actual] kal_fatal never returns** (see
  ADJUDICATION NOTE) → graceful path unreachable; expected soak = r226-identical.

## Expected Hermes soak read (IF flashed; paired DB 1ca5dce3)

**RECOMMENDATION: WITHHOLD + adjudicate the options card first** (the dispatched
build cannot produce its stated effect; observable = r226-identical).

If flashed anyway: ONE type(6) frame per MD life-cycle (code1=21, code2=5126579,
the sim_get_ps_info+0x9E→ret datum — now confirmed twice), NO fault change, NO
"reset MD after WDT" change (pairs ~300s apart continue), SIM NOT_READY, zero
3661119, zero INVALID. Any OTHER signature = adjudicate.

## OPTIONS CARD (Hermes adjudicates)

- **Option A (RECOMMENDED) — silent graceful return (the mechanism that actually
  achieves the dispatch's stated effect)**: drop the bl kal_fatal from the fire
  path — `mrs r12,apsr / cmp.w r0,#0x1000 / bhs normal / movw r0,#0xa03 / bx lr
  / normal: msr+displaced+b.w` (~28 B). NO report — but both datums the report
  existed to capture are ALREADY r226-PROVEN FACTS (this_sim==NULL; indirect
  caller = sim_get_ps_info, ret 0x4E39B3). On fire: r0=SIM_NO_INSERTED, LR =
  0x4E39B3 INTACT (no bl!), bx lr legal, caller branches per its own logic, body
  never executes, no memset fault, no EX, no WDT reset, MD keeps running → the
  dispatch's own "SIM NOT_READY with zero resets = fix mechanically works, RCA
  moves upstream (why the sim_context_g entry is NULL)" read becomes reachable.
  Cost: no report trail. Needs ONE Hermes adjudication (deviates from the
  dispatched candidate = one variable, same delta class, same window, ~28B fit).
- **Option B — flash r227.img as built**: observationally r226-identical (graceful
  path unreachable dead code). Harmless but zero new information; burns a cycle.
- **Option C — keep r226 on device; treat RCA as upstream**: the caller is now
  NAMED and the datum DOUBLE-CONFIRMED; the open question is upstream (why
  sim_context_g's entry is NULL at this stage of MD bring-up — task-context
  pointer lifecycle in the closed sim task). Analysis-only next phase possible.
- Report-once-AND-survive is IMPOSSIBLE via kal_fatal (terminal, triple-proven).
  Any "report" requires the fatal tail; any survival requires skipping it.

## Rollback anchors (intact)

- r219b f85ff9a545907e10f36040ca5f7a5d57 + PAIRED DB 1ca5dce3
- r222 0bd92905fe4367bdf7c54f75fc0907f0
- r224 c396cd05f5e6d13c9d53e293a4c15c76
- r225 863a83ce75bef9fef32a478014ca8a8e
- r226 de22ce719f27b0006b120772c032757c **ON DEVICE** (+ /sdcard/r226_staging.img)
- r227 eb938c7d4617c5e6b15377ccd7c87081 (FILE ONLY — NOT staged, NOT on device)
- PAIRED DB for r227: 1ca5dce3 UNCHANGED (payload-only law)

## Laws compliance

- Zero device contact (no adb/COM/reboots): COMPLIANT (phone untouched on
  r226 de22ce71 + DB 1ca5dce3; r227.img never left this folder).
- Server READ-ONLY: grep/sed/nm/ls + objdump only; self-cleaning /tmp scratch
  (mktemp + rm -f inside the same ssh session; phase-301/302 precedent; no tree
  writes, no builds).
- Every claim cites real tool output: md5s (hashlib), enum (sed/grep numbered
  lines, sim_public_enum.h L452-480), declaration (sim_private_api.h L720),
  caller treatment (r219.elf objdump on extracted bytes), terminal chain
  (r219.elf objdump: kal_fatal body + fatal_error_handler 292B +
  common_exception_handler 48B), verify 19/19, objdump deployed-bytes authority,
  offline gate.

## Residual unknowns

- U-303-1: WHICH mechanism Hermes adjudicates (options card A/B/C) — build
  delivered per the dispatched candidate; the EFFECT premise is falsified.
- U-303-2: why sim_context_g's entry is NULL at this stage (upstream RCA —
  closed sim task; dispatch's own "fix mechanically works" branch).
- U-303-3: AP-kernel print-table derivation stays INFERRED (kernel sources
  absent server-side; unchanged from phase-302).

## Files

make_r227.py, verify_r227.py, offline_check_phase303.py, r227.img,
CLAIMED_phase303.txt, index.json, logs/00_md5s.txt,
logs/t1_sim_enum_decode.out.txt, logs/t1b_enum_caller_decode.out.txt,
logs/t1c_enum_full_caller.out.txt, logs/t3_objdump_r227_tramp_wrapper.out.txt,
logs/make_r227.out.txt, logs/verify_r227.out.txt, logs/t3_deployed_hex.txt,
scripts/t1_sim_enum_decode.py, scripts/t1b_enum_caller_decode.py,
scripts/t1c_enum_full_caller.py, scripts/t3_objdump_r227.py,
scripts/dbg_capstone.py, scripts/dbg_objdump_mrs.py (decode-debug transcripts
of the MRS-R12 byte-order catch: eff3048c [SYSm=4, wrong] vs eff3008c [correct]).
