# Round 206b — QUCE-entry marker instrumentation (PLAN step 2, INBOX 06:52/07:03)

## Phone: UNTOUCHED. Hermes-only flash. No adb writes, no push, no reboot.

## Result
**r206b.img built + byte-verified. md5 `cbddd922ef5e8ceb5d7ddba6e47a0943` (9,003,520 B)**
Base chain: r198 → … → r202b → r205b → r206a (7cd18870) → **r206b**.

One variable vs r206a: QUCE_Send_To_Queue (0x482964) entry redirected to a marker
cave. At every enqueue the queue's deep state is checked; a failing check raises a
DISTINCT software fatal instead of the undiagnosable data abort:
| check | offset | marker (dmesg "fatal error code 2") |
|---|---|---|
| `[q+0x0C] == 0x51554555 'QUEU'` | id | **0x371 = 881** |
| `[q+0x2C] (qu_start) < [q+0x30]` | ring order | **0x372 = 882** |
| `[q+0x38] (qu_write) ∈ [start,end)` | write cursor | **0x373 = 883** |
All pass → resume stock at 0x482968, behavior byte-identical to r206a.
`r1 = queue object pointer` is passed to kal_fatal_error_handler_int 0x37D3D8.

## Why markers, not another guard (REA evidence, r198_base.elf sha256 d56d9eb0…)
1. **code2=3661119=0x37DD3F = return-of-`bl kal_enque_msg`@0x37DD3A, |1 thumb bit**
   (bl at 0x37DD3A–0x37DD3D → ret 0x37DD3E; capstone, phase-207 folder dump).
2. `POP {…,PC}` never reloads LR ⇒ LR-register window with value 0x37DD3E:
   kal_enque_msg 0x37F402–0x37F441 (**no queue derefs** — arg checks/stack only),
   do_send 0x37DD3E–0x37DD52 (`ldrh r1,[r5,#2]`; r5 derefed-safe since entry),
   reporter 0x37d3d8 0x37D3D8–0x37D3DE (push/movs only). **No faulting deref exists
   in any window** ⇒ the abort is DEEPER (enqueue engine internals), and code2 is
   the unwound KAL-frame return recorded by the handler.
3. CCCI1-DUMP identical across r205b (595.9s) and r206a (854.9s): words 0x517C3B/57/7F/9D
   are the modem exception-vector handlers — 0x517C3B is inside **Undef_Instr_ISR**
   (0x517C3A size 0x1C, REA) — NOT a call stack; 0x700309F0 = offender-PC candidate in
   the QUC RAM region (PT[3]: VA 0x70000000 @ file 0x768000, RWX); 0x1069A4 = ARM
   veneer block in ROM (PT[1] R-X). Same fault site in both builds; r206a only
   **delayed** onset (607s → 854.9s) — same conclusion Hermes drew.
4. kal_enque_msg xrefs (REA ev_50874ff0): **4 call sites**, only 0x37DD3A guarded
   (r205b/r206a). UNGUARDED: 0x37DE4A (do_send_msg_adt.isra.0.constprop.2),
   0x37E5E8 (__msg_send_ext_queue — r205b guards its 0x37E5E0 entry pre-call),
   0x11CFA6 (tst_msg_send_ext_queue). Hooking QUCE entry is **site-agnostic**: any
   caller that bypasses the guarded sites still flows through 0x482964.
5. kal_fatal_error_handler_int = **0x37D3D8** (size 0x50, REA ev_1d3e987b) — the same
   reporter kal_enque_msg uses for 0x307/0x308/0x309; prior rounds saw "fatal 775"
   in soak logs ⇒ software fatals surface in dmesg as "fatal error code 2 = <code>".

## Patch (103 B vs r206a: 98B code + 4B literal + 4B hook; all inside dead body)
```
0x482964: b.w 0x30D10            (was push.w {r4-r8,lr} = 2de9f041 — replicated in cave)

0x30D10  push.w {r4-r8,lr}      ; replicate
0x30D14  push  {r2,r3}          ; save size+prio
0x30D16  mov   r4, ip           ; stash caller ip (r4 already saved)
0x30D18  ldr   r2,[r0,#0x0C]    ; qu_id
0x30D1A  ldr   r3,[pc,#0x5C]    ; 0x30D74 = 'QUEU'
0x30D1C  cmp   r2,r3
0x30D1E  bne   0x30D3E          ; -> FATAL 0x371
0x30D20  ldr   r2,[r0,#0x2C]    ; qu_start
0x30D22  ldr   r3,[r0,#0x30]    ; qu_end
0x30D24  cmp   r2,r3
0x30D26  bhs   0x30D4C          ; -> FATAL 0x372
0x30D28  ldr   r2,[r0,#0x38]    ; qu_write
0x30D2A  ldr   r3,[r0,#0x2C]
0x30D2C  cmp   r2,r3
0x30D2E  blo   0x30D5A          ; -> FATAL 0x373
0x30D30  ldr   r3,[r0,#0x30]
0x30D32  cmp   r2,r3
0x30D34  bhs   0x30D5A          ; -> FATAL 0x373
0x30D36  mov   ip,r4            ; restore
0x30D38  pop   {r2,r3}          ; restore size+prio
0x30D3A  b.w   0x482968         ; sane -> stock continue
0x30D3E/4C/5A (markers): mov r1,r0; movw r0,#0x371/0x372/0x373;
             bl 0x37D3D8; b.w 0x30D68 (fallback)
0x30D68  mvn r0,#0x12 ; add sp,#8 ; pop.w {r4-r8,pc}   ; fallback: -19 → QUCE bad-id
0x30D74  .word 0x51554555       ; 'QUEU' literal
```

## Register audit
Pass path preserves r0,r1,r2,r3,ip exactly; r4 scratch value is stock-clobbered
anyway (stock re-does `mov r4,r0` @0x482968); r5-r8 untouched. Cave only READS
queue fields — no writes, so a passing enqueue is behaviorally identical to r206a.
Marker paths are fatal (no return); fallback path returns -19 → kal_enque_msg's own
0x308 fatal (776) — a distinct, visible, balanced-stack outcome if 0x37D3D8 ever
returns.

## Cave space
0x30D10 = `UL1D_MIPI_MetaBsiDebug` body (symtab size 0x118, ends 0x30E28 before
`UL1D_MIPI_Tx_TpcConfig` @0x30E29). REA xrefs = [] (ev_9e986e3d). No `__*_veneer`
in 0x7003xxxx references it (veneer list: Tx_TpcConfig/TX_WIN/RX_WIN only, symtab).
Same dead-family as soak-proven `UL1D_MIPI_PA_GetSupportBand` (r205b). Cave region
0x30D11 in symtab is thumb|1; real even start 0x30D10 used (found via keystone
failure on odd address — caught by layout asserts).

## Verification (all from real tool output)
- keystone assemble + capstone disasm of every patched byte: in build log ✓
- byte diff vs r206a: exactly 103B @ 0x30D10–0x30D71 (code), 0x30D74–0x30D77 (literal),
  0x482964–0x482967 (hook); zero other bytes ✓ (untouched 2B gap 0x30D72–73 ✓)
- stock bytes at hook (2de9f041) and resume (04460e46) asserted before patch ✓
- all r205b/r206a guards + dispatcher + splice + sentinels re-asserted intact ✓
- literal readback 55455551 ✓

## Soak interpretation key (for Hermes)
| dmesg signature | meaning | next |
|---|---|---|
| `code 2 = 881` (0x371) | stale/reused object with WRONG id reaches QUCE | r207: guard at QUCE (or fix caller) |
| `code 2 = 882` (0x372) | ring start>=end visible at QUCE entry | r207: ring-order guard at QUCE |
| `code 2 = 883` (0x373) | qu_write outside ring at QUCE entry | r207: write-cursor guard |
| `code 2 = 776` (0x308) | marker fired then fatal-handler RETURNED (unexpected) | report to opencode |
| `code 2 = 3661119` persists, no 88x | queue state fully sane at QUCE entry ⇒ fault inside QUC internals (0x3FB0B8 worker / 0x7003xxxx offender region) | r206c: instrument QUC + FAR capture |
| clean soak | bypass caller or guard window fixed the visible crash | verify, then repeat-soak |

## Build chain
| build | base | md5 | change | result |
|---|---|---|---|---|
| r205b | r205a | 4cf1e8af | entry-range guards | 3661119 @607s |
| r206a | r205b | 7cd18870 | + TCB-content guard @0x37DD34 | 3661119 @854.9s (delayed) |
| **r206b** | r206a | **cbddd922** | **QUCE-entry marker instrumentation** | built, awaiting Hermes flash decision |
