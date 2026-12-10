# Round 199 — kal_enque_msg crash decoded: it is NOT the SIM queue; the phone watchdog-crashes every ~6 s (modem-ver-199)

## What I verified live (read-only, phone on r198, uptime 3068 s)

- On-device md5 = 785c9e9f… = r198 confirmed.
- `:529` count: 8 — effectively gone (was 23+/window). The UMTS fix held.
- BUT `fatal error code 1 = 4` count = 3 events, and dmesg shows them **repeating every ~6.1 s**
  (3079.53, 3085.63, 3091.80 …). code 1 = 4 = data abort (same as all project fatal-1 crashes).
- **rild is NOT running.** Only `gsm0710muxd` (PID 10515) is alive; radio log loops
  `RILD initialize not completed, wait for 200ms` / `ICC read not ready`.
- So r198's "stable, zero crashes" verdict was a **timing artifact** — the earlier check window
  happened to fall between watchdog cycles. The modem is crash-looping slowly (assert → MD reset
  → ~6 s later the same message re-fires), which is why rild can't complete init.

## Crash decoded (binary-only, from r198_base.elf)

`fatal code 2 = 3667073 = 0x37F481` → `kal_enque_msg @0x37F403, +126`.

Disassembly of the faulting block (0x37F474…0x37F484):

```
0x37F474: mov  r0, r4            ; r4 = task control block (first arg)
0x37F476: ldr  r3, [r4, #0x4c]   ; r3 = TCB->message-queue struct ptr
0x37F478: ldrb r5, [r3, #0x2c]
0x37F47C: bl   0x482F68          ; queue-get/free ring slot
0x37F480: ldr  r3, [r4, #0x4c]   ; <== CRASH (+126)
0x37F482: strh r0, [r3, #0x28]   ; write index into queue struct
```

The crash is a **read of TCB->[0x4c]** — i.e. the *task control block's queue pointer* is
unmapped/garbage at the moment kal_enque_msg runs. This is the classic signature of
**sending an ILM to a task whose control block was never initialized** — exactly the
SIM-task-substrate class of failure, but now we have the precise mechanism: some sender calls
`kal_enque_msg(dest_task_cb, …)` where dest_task_cb->[0x4c] is junk. The task is dead/unspawned;
its TCB is a hollow shell.

## Why this matters for the next step

- The crash is **not** in a queue-full condition (no ring math at fault); it is a **bad TCB
  dereference**. Two candidate fixes:
  - **(a) identify the SENDER** — the `bl 0x482F68` caller chain and the TCB identity (whose
    queue ptr is junk) — decode `code 1 = 4` paras or xref calls to kal_enque_msg with a
    constant TLM/ILM dest; if ONE sender hammers a dead task (likely the dead SIM task),
    stub that one call site = 4-byte patch.
  - **(b) guard inside kal_enque_msg** — validate `[r4,#0x4c]` before the store (5-6 bytes) —
    turns every dead-task send into a silent no-op. Broader but masks the symptom.

## r199 plan (NO flash yet — decode first)

1. Find who passes the dead TCB: dump all `bl kal_enque_msg` call sites from the ELF,
   decode each caller's r4 setup, identify which caller's dest task is the dead SIM task
   (the MOD_SIM task id is known from earlier rounds).
2. Read the crash paras from dmesg (`offender` line + code2 = fault VA 0x37F481 = the ldr;
   the aborting instruction's r4 value would come from the MD exception dump — AEE/DB via ccci).
3. Choose (a) targeted stub vs (b) in-function guard; build r199 = r198 + one fix only;
   byte-assert; flash only after your go.

## State
- Phone: r198, uptime 3068 s+, SIM NOT_READY, no bars, muxd alive, rild dead (loop).
- No writes this round. Next concrete artifact: caller xref table for kal_enque_msg.

## Cross-check vs opencode's "muxd lifecycle" diagnosis (17:02 paste) — REFUTED

Its claim: "modem firmware ✅ stable, zero asserts; blocker is Android service lifecycle (muxd dies silently)".

Live verification (same phone, minutes later):
- `su dmesg` shows the SAME kal_enque_msg fatal (code1=4, code2=3667073) firing at 3572.4 / 3578.7 / 3584.7 s
  — the 6.1 s loop NEVER stopped. Its "0 crashes" count came from `adb shell dmesg` WITHOUT su
  (shell user can't read kernel log) — measurement bug, not stability.
- muxd is alive (PID 11737 @20:38) with /dev/ttyC0 open, stdout/stderr → /dev/null (that's why "silent").
  Its PID churned 10515 → 11115 → 11737 over ~35 min: it dies on SOME MD resets (port EIO), not all.
- rild can't start because the CMUX handshake never completes — because the MD resets every 6 s.

Corrected causal chain:
kal_enque_msg TCB->[0x4c] crash (dead-task ILM) every 6.1 s → MD watchdog reset →
CCCI/tty churn → muxd occasionally exits (clean, silent) → no EIND/CMUX completion →
rild never initializes → no AT → no SIM → no bars.

Conclusion: the blocker is still the modem crash loop (r199 task unchanged: xref the
kal_enque_msg sender, stub it). "Modem solved, Android service issue" is backwards.

## Audit of opencode's 17:12/17:13 analysis — arithmetic error found

Its "correction" (crash in kal_retrieve_eg_events, not kal_enque_msg) is WRONG:
- dmesg value is 3667073 (decimal) = 0x37F481 — NOT 0x37FB01 (that decimal would be 3668737).
  It re-parsed the decimal as hex, a 1664-address jump into a different function.
- 0x37F481 sits inside kal_enque_msg (0x37F403+126) at `ldr r3,[r4,#0x4c]` — my original decode stands.
- Its disassembly of kal_retrieve_eg_events is real work, but it disassembled the WRONG function.

What it got right anyway (by luck of proximity, both KAL msg infra):
- Only 4 generic BL callers of kal_enque_msg -> per-caller stubbing is not the lever.
- Conclusion that an IN-FUNCTION guard is the right fix — agreed, but at kal_enque_msg, guarding
  the [r4,#0x4c] chain at 0x37F476/0x37F480.

## Live monitor (this session, 4091-4156 s): crash loop STOPPED

- fatal1_total = 4 and FROZEN across 65 s (was +1 per 6 s).
- muxd now STOPPED, rild STOPPED, SIM NOT_READY — daemons exited; without them nothing re-fires.
- Interpretation: the 6 s crash loop was driven by a persistent sender (likely rild-init/muxd traffic
  keeping the MD busy); once both daemons died, the MD went quiet. This CONFIRMS the loop was
  message-driven, not timer-driven — and means the phone will crash-loop again on next daemon restart
  unless kal_enque_msg is guarded first.

## r199 build decision (pending user go)

Guard at 0x37F476 entry-block: validate [r4,#0x4c] != NULL/unaligned before use; on fail, return
harmless value (mirror its existing error paths movs r0,#2 style). Caveat: blind NULL-guard can
mask a REAL init bug — log-first alternative: keep a counter in unused RAM and dump via existing
assert hooks. Recommend: NULL-guard + counter, single 12-16 byte patch, r198 base.
