# Round 205 — Fixed send-guard at __msg_send_ext_queue MLA

## Phone: r202b (ab0a742c) — stable, rollback anchor

## r204g post-mortem (both bugs verified byte-level)
1. CAVE COLLISION: send-guard at 0x30B3A overwrote the LIVE dispatcher cave
   (hook 0x38B26C → 0x30B3A). Every L4 dispatch ran guard code on dispatcher
   registers and ended in pop {r2-r6,pc} from caller frame. The 606s crash
   code2=0x38B36B = layer4_task_main+0x23 is where the corrupted frame lands.
   SELF-INFLICTED.
2. POLARITY INVERTED: bhi branched to stock deref on INVALID and fell through
   to fake-success on VALID. Guard never functioned.
3. r204g "3661119 eliminated / 10-min stable" = dispatcher disabled by corruption.
   UNPROVEN.

## Crash mechanism (decompiled, verified)
__msg_send_ext_queue:
  ldrh r0,[r4,#2]                    ; dest module id
  bl kal_get_task_index_From_mod_task_g
  ldr r6,[r3]                        ; task_info_g base
  mla r6,r3,r0,r6                    ; entry = base + 0x2C*idx ← HOOK HERE
  ldr r0,[r6,#0x14]                  ; ← FAULTS: entry = 0x37E5CB (code region)
Invalid dest (0x775-class) → garbage task index → garbage entry → wild deref.

## Fix design
Hook 0x37E5E0 (MLA, 4B) → cave @0x30B80 (dead body 0x30B80-0x30BE4):
  mla r6, r3, r0, r6           ; replicate
  mov ip, r6
  lsrs ip, ip, #24
  subs ip, ip, #0xF2
  cmp ip, #1
  bhi INVALID                  ; top8 ∉ {F2,F3} → fake success
  movs r3, #0                  ; valid → replicate replaced insn
  b.w 0x37E5E6                 ; resume stock deref + enqueue
INVALID:
  b.w 0x37E600                 ; stock success tail (r0=1; pop {r2-r6,pc})

No invented epilogue: 0x37E600 IS the function's own success return.
Prologue push already happened → pop is stack-correct.

## Build chain
| build | base | md5 | change | result |
|---|---|---|---|---|
| r202b | r198 | ab0a742c | stable 4-range whitelist | 40+ min zero-fatals **← anchor** |
| r202m | r202d | a6867238 | + 0x775 skip + DHL print | 8 min zero-fatals |
| r203f | r203e | aeadc290 | + 0x4C62 trap | handler entry REACHED |
| r203g | r203e | 33ca4fd5 | + 0x4C61 trap | splice site REACHED |
| r204f | r204e | 017d68c9 | all traps removed, full splice BL | crash @186s (wild-write) |
| **r205a** | r204f | TBD | **send-guard at MLA** (fixed from r204g) | **current** |

## Rules
One variable per build. Self-audit before flash. Logs every boot.
## Acceptance
10-min soak: ZERO 3661119 AND ZERO 0x38B36B-class fatals.
If stable → r205b = + CMUX range (Phase 2, now safe because sends can't crash).
