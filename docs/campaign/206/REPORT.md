# Round 206a — TCB-content validation at do_send_msg enqueue (rung 2)

## Phone: r202b (ab0a742c) — stable, rollback anchor. **r206a NOT flashed; user-only.**

## Result
**r206a.img built + byte-verified. md5 `7cd18870f295f4f6605a4f596211ca22`**

One variable on top of r205b: after `ldr r0,[r6,#0x14]` loads the dest-task QUEUE
object pointer, its CONTENT is validated before `bl kal_enque_msg`. Invalid →
fake-success (shared r205b INVALID tail). Valid → stock enqueue.

## REA/IDA evidence (r198_base.elf, sha256 d56d9eb0…, base 0x0 = script VA)
| fact | evidence |
|---|---|
| `kal_create_task` 0x37FD14: TCB=alloc(196)+memset0, TCCE fills it; v11[42/44/45]=id/prio/prio-node | ev_e5c9a47e… |
| `TCCT_Create_Task` 0x6B173C writes id **0x5441534B 'TASK' @ task+12** (0x6B186A) | ev_7d4c8ad3… |
| `kal_enque_msg` 0x37F402 passes **a1 unchanged** to QUCE (`MOV R0,R4` @0x37F430, `BL QUCE` @0x37F442); derefs `*(a1+76)` stats ptr | ev_0daf64f7… |
| `QUCE_Send_To_Queue` 0x482964 **first check `*(u32*)(q+12) != 0x51554555 'QUEU'` → -19**; +24 u8 flag; +36 msg-size | ev_709be881… |
| `QUC_Send_To_Queue` 0x7003CE30: qu_start **+44**, qu_end **+48**, qu_write **+56** (+32 count, +36 msg-size, +40 avail, +68 susp-list); persisted `qu_write ∈ [start,end)` | ev_119fbb23… |
| ⇒ **entry[+0x14] is a Nucleus QUEUE object** (not the NU_TASK — 'TASK' id lives elsewhere) | — |
| crash **3661119 = 0x37DD3F = LR after `bl kal_enque_msg` @0x37DD3A** (data abort inside enqueue on stale object) | stock disasm |

Design choice per plan: **(a) magic + (c) queue structural** combined.
(b) task-state not applicable — the object held at entry[+0x14] is a QUEUE;
the NU_TASK state field is not reachable from this pointer cheaply.
The id check alone was ruled insufficient: the observed 607s data abort means the
stale object PASSED QUCE's id check (freed-and-reused window) — same lesson as
r205b ("valid-range ≠ live"); pointer sanity is what kills the wild-write case,
id kills the freed/zeroed case (else stock gives fatal 775/0x308 instead).

## Patch (46 bytes, all inside dead `UL1D_MIPI_PA_GetSupportBand` body 0x30B95–0x30BED
+ 4B hook; proven dead: r205b already overwrote its head 0x30B9E–0x30BBE, 10-min soak OK)
```
0x37DD34: b.w 0x30BBE            (was ldr r0,[r6,#0x14]; movs r2,#0x10 — replicated in cave)

0x30BBE  ldr  r0,[r6,#0x14]      ; replicate (queue ptr)
0x30BC0  movs r2,#0x10           ; replicate (msg size arg)
0x30BC2  ldr  r3,[r0,#12]        ; qu_id
0x30BC4  ldr.w ip,[pc,#0x20]     ; const @0x30BE8 = 0x51554555 'QUEU'
0x30BC8  cmp  r3,ip
0x30BCA  bne  0x30BB8            ; INVALID → shared fake-success tail
0x30BCC  ldr  r6,[r0,#44]        ; qu_start (r6 dead after call site, pop-restored)
0x30BCE  ldr.w ip,[r0,#48]       ; qu_end
0x30BD2  cmp  r6,ip
0x30BD4  bhs  0x30BB8            ; start >= end → dead
0x30BD6  ldr  r3,[r0,#56]        ; qu_write
0x30BD8  cmp  r3,r6
0x30BDA  blo  0x30BB8            ; write < start → wild
0x30BDC  cmp  r3,ip
0x30BDE  bhs  0x30BB8            ; write >= end → wild
0x30BE0  b.w  0x37DD38           ; VALID → stock (movs r3,#0; bl kal_enque_msg)
0x30BE8  .word 0x51554555        ; 'QUEU' literal (word-aligned, not executed)
```
INVALID tail 0x30BB8 = r205b's own `movs r0,#0; b.w 0x37DDEE` (fake success, returns 0
like a failed enqueue at 0x37DD40 `beq` would — same caller-visible convention).

## Register audit
r0/r1/r2 preserved (args for kal_enque_msg). r3 clobbered — stock sets `movs r3,#0`
immediately at 0x37DD38. ip clobbered — r205b guard clobbers it on the same path
(soak-proven safe). r6 clobbered — not read after the call site; restored from stack
by the tail `pop {r4-r7,pc}`. NULL entry[+0x14] keeps STOCK behavior (kal_enque_msg
fatal 775.1) — deliberately unchanged (not the crash class; one variable per build).

## Verification (all from real tool output)
- keystone assemble + capstone disasm of every patched byte: shown in build log ✓
- byte diff vs r205b: exactly 46B — 0x30BBE–0x30BE3 (code), 0x30BE8–0x30BEB (literal),
  0x37DD34–0x37DD37 (hook); **zero** other bytes ✓
- stock bytes at hook site match pristine r198_base.bin (70691022) ✓
- all r205b guards + dispatcher + splice + sentinels re-asserted intact ✓
- cave ends 0x30BEC ≤ 0x30BED (next symbol `UL1D_MIPI_MetaGetTpcCW`) ✓

## Build chain
| build | base | md5 | change | result |
|---|---|---|---|---|
| r202b | r198 | ab0a742c | stable anchor | **← phone is here** |
| r205b | r205a | 4cf1e8af | do_send + ext_queue entry-range guards | 3661119 @607s — necessary, not sufficient |
| **r206a** | r205b | **7cd18870** | **+ TCB-content guard @0x37DD34** | built, awaiting user flash |

## Acceptance (10-min soak, READ-ONLY adb logs)
PASS = zero 3661119 (0x37DD3F) and zero 0x38B36B-class fatals.
If 3661119 persists → stale object passes id+ring checks → r206b per plan:
instrument inside QUCE (capture corrupted queue state at enqueue time).
