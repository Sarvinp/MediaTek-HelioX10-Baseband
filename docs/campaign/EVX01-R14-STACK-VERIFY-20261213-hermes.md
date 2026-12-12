# r14 pre-flash verification — SIM stack watermark + boundary analysis (2026-12-13, Hermes)

Read-only dispatch: no flash, no reboot, no handset modification. This report
answers "verify the r14 experiment / stack-boundary hypothesis" from the SAVED
records only, and states the missing dependency.

## 1. Runtime result of r14 — DOES NOT EXIST

No r14 EDBGINFO capture exists in the workspace, the campaign folder, or the
server audit directory. r14 was never flashed (the handoff did not authorize it;
the phone remains on r13b, 290307d7, SIM NOT_READY). Everything below is
therefore evidence about the r11 baseline that the r14 trial will be measured
against, plus the deployment dependency.

## 2. Verifier baseline on the saved r11 dumps — PASS

`read_evx01_sim_stack.py --expect-allocation 3008` on both saved r11 EDBGINFO
dumps returns, for both:

| dump | task | configured | allocated | match | saved reason | saved PC |
|---|---|---|---|---|---|---|
| MDLog1_2026_1212_234516.bin | KSATSIM | 3,040 | 3,008 | true | 4 | 0x7003a490 |
| MDLog1_2026_1212_235022.bin | KSATSIM | 3,040 | 3,008 | true | 4 | 0x7003a490 |

The verifier's EXTSRAM layout (0x13B71FC ↔ 0xF276D000) independently matches the
region map this workspace derived from the same dumps earlier — two independent
mappings agree.

## 3. NEW evidence: the stack watermark (both dumps identical, deterministic)

Walking the KSATSIM stack region from the `STACKEND` sentinel at the low limit:

| task | bounds (low..high) | alloc | deepest used | free at fault | usage |
|---|---|---|---|---|---|
| KSATSIM (SIM1) | 0xF393A800..0xF393B3C0 | 3,008 | 0xF393A858 | 88 B (80 + 8 B sentinel) | **97.1%** |
| KSATSIM2 (SIM2, control) | 0xF393B7C0..0xF393C380 | 3,008 | 0xF393C170 | 2,472 B | 17.6% |

Reading:

- The primary SIM task was **97.1 % through its stack** at the saved fault: only
  88 bytes remained above the sentinel, and the faulting frame (`TCCT_Protect`
  prologue: `push {r4-r8,r10,lr}` = 28 B, then `sub sp,#28`) needs ~56 B before
  its own calls. The boundary crossing is arithmetic, not speculation.
- The control task (identical binary, identical 3,008 B allocation, SIM2
  workload) sits at 17.6 % — the exhaustion is specific to the SIM1 runtime
  workload, not a build-wide stack defect.
- The `STACKEND` sentinel is INTACT in both dumps. This does NOT weaken the
  overflow reading: the MPU guard blocks the write *before* it lands — that is
  precisely why the fault surfaces as `ex_stack_overflow_check_by_mpu` → 521
  instead of silent corruption. Intact sentinel + guard-fault-at-a-push = the
  overflow was stopped at the boundary.

## 4. Pre-fault SP / fault address — what the records support

- Fault PC: 0x7003A490 = `TCCT_Protect` entry; instruction bytes
  `2d e9 f0 4f` = `push {r4-r8,r10,lr}` (ELF INTSRAM @ VA 0x70000000, file
  0x7A2490) — confirmed from the archived ELF.
- Saved fault record (`error_param_g` @0xF32704A0): reason 4, PC 0x7003A490,
  +0x08 = 0xF276E118 (EXTSRAM pointer — field role unproven), +0x20 = 0x37E749,
  +0x24 = 0xF3928390 (task-table vicinity). **The pre-fault SP itself is not
  stored in the saved record** — labeled unproven.
- Bracket from the watermark: at the fault the SP was within the final
  ~88 bytes of the stack (deepest landed write 0xF393A858; the blocked push
  targeted below 0xF393A800). The guard blocked it, so the exact attempted SP
  is unrecoverable from these records. Labeled unproven with the bracket stated.
- Wild-SP alternative: NOT supported by the saved evidence — the fault is at a
  push inside a legit frame, the sentinel and the rest of the region are
  orderly, and the control task in the same binary is healthy.

## 5. Verdict per the dispatch tree

- The stack-boundary hypothesis is **SUPPORTED by saved evidence** (upgraded
  from hypothesis): primary-SIM stack exhaustion at 97.1 % with the guard
  stopping the next push.
- The r14 +1 KiB trial is the right sole-variable test. The saved watermark is
  the depth reached *before the guard fired* — the true requirement is
  ≥ ~2,980 B and is otherwise unknown; if it exceeds 4,032 the fault recurs and
  the r14 dump's own watermark will then measure the true depth directly (the
  experiment is self-instrumenting).
- Prediction recorded in advance: if the r14 boot shows KSATSIM allocated
  4,032 and the [EXC]/521 chain disappears, the boundary cause is confirmed.

## 6. Deployment dependency (missing)

The r14 candidate (modem_1_lwg_n-EVX01-sweep-r14-simstack4048.img, md5
aed28d9d59d7cad72e2df9a35caa4e07, sha256 3d3dde3d…, one byte vs r13b @img
0x6D04D1) is built, verified, and mirrored to
`/tmp/codex-r11-source-audit.xBVG4MaJ/r14-candidate.img`. The missing
dependency is the **flash authorization + a supervised flash session** (the
handset procedure is proven: r11/r13/r13b were all flashed with on-device
verification; rollback r11 is staged). No other dependency is missing: DB and
NVRAM baseline are fixed and already on the handset, and the verifier tooling
works on freshly pulled dumps.

## Method notes

- Both dumps parsed with the read-only verifier plus an extension script
  (scratch `stack_deep.py`, `watermark.py`); the verifier's EXTSRAM mapping was
  independently re-derived and matches.
- No subscriber identifiers read or copied. Handset untouched this turn.
