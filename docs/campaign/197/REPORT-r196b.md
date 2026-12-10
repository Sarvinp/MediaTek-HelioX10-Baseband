# r196b Build Report & Verification
**Folder:** modem-ver-197
**Date:** 2026-10-26

---

## Critical finding from l4ctcm_start_cnf_hdlr disassembly

The original instruction at 0x3E7C2C is **BL** (not B.W as the user's scan reported).
Both original (0xF7BA/0xFE64, bit12=1) and our replacement (0xF602/0xB8D8, bit12=1)
are BL instructions. This is correct — same instruction type, different target.

**More important:** The caller sets port to 42 at 0x3E7C2A (`strb r2, [r3]`)
BEFORE the BL. tcm_ready internally saves port (42), "sets" it to 42, sends URC,
"restores" to 42. So port IS 42 throughout — our splice's explicit port-switch
code is redundant but harmless (defensive programming).

## What r196b contains

### Edit 1: at_ready bitmap gate NOPed (2 bytes)
```
0x3A1EE0: 0BD5 → 00BF  (BPL→NOP)
```
Now the URC send is unconditional when l4c_at_ready_rind is called.

### Edit 2: Splice cave at 0x1E9DE0 (30 bytes) + B.W redirect (4 bytes)
```asm
push {r4, lr}              ; save r4, return address
bl   tcm_ready             ; +EIND:64 (proven working, 3x)
movw r4, #0x47E0           ; &rmmi_ptr_g (redundant port switch,
movt r4, #0xF327           ;  but defensive)
ldr  r4, [r4]              ; context ptr
ldrb r1, [r4]              ; saved port (already 42 from caller)
movs r2, #42
strb r2, [r4]              ; port = 42 (no-op)
bl   at_ready              ; +EIND:128 (un-gated by Edit 1)
strb r1, [r4]              ; restore port (no-op)
pop  {r4, pc}              ; return to l4ctcm_start_cnf_hdlr
```
Redirect: BL at 0x3E7C2C → splice at 0x1E9DE0.

### Edit 3: LR-safe trampoline at 0x1EA224 (16 bytes)
```asm
push {r4, lr}              ; save r4, LR
ldr  r0, [pc, #8]          ; load fake data address
bl   sim_ready_handler     ; call handler
pop  {r4, pc}              ; restore, return
nop                        ; padding
.word 0x001EA240           ; literal: fake data address
```

### Bug 2 fix: orphan bytes reverted
0x1EA234-0x1EA23B restored to r190 originals.

## Verification summary

| Check | Result |
|-------|--------|
| Edit 1 BPL NOPed | ✓ verified in disassembly |
| Edit 2 BL targets tcm_ready (0x3A28F8) | ✓ capstone: bl #0x3a28f8 |
| Edit 2 BL targets at_ready (0x3A1EC8) | ✓ capstone: bl #0x3a1ec8 |
| Edit 2 redirect decodes to splice | ✓ 0x3E7C2C → 0x1E9DE0 |
| Edit 2 redirect is BL (matches original) | ✓ H2 bit12=1 |
| Edit 3 PUSH/POP LR-safe | ✓ capstone verified |
| Edit 3 LDR literal correct | ✓ 0x1EA230 = 0x001EA240 |
| Port switch in splice | ✓ STRB (byte), matches tcm_ready's pattern |
| rmmi_ptr_g address | ✓ 0xF32747E0 (verified in r190.img literal pools) |
| Orphan bytes cleaned | ✓ 0x1EA234-0x1EA23B = r190 originals |

## Byte diff: 52 bytes (correct count)

Edit 1: 2 + Edit 2 splice: 30 + Edit 2 redirect: 4 + Edit 3: 16 = 52

## Image identity
- **md5:** 2efd09e8e2d38a2b59caf99b32044391
- **Size:** 9,018,464 bytes
- **Base:** r190.img (446572bf)

## Expected radio log after flash
```
+EIND: 64    ← from tcm_ready (proven 3x on r190)
+EIND: 128   ← from at_ready (now un-gated + port correct)
(no timeout)  ← muxd proceeds to CMUX
RILD either initializes or hits next wall
```

## Rollback
r190.img (md5 446572bf) — unchanged on disk at D:\htc-modem\modem-ver-190\
