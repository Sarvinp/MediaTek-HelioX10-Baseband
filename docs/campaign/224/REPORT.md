# phase-299-r224-wrap-entry-capture — REPORT

**Deliverable**: `r224.img` md5 `c396cd05f5e6d13c9d53e293a4c15c76`, 9,001,272 B
= r222 base `0bd92905fe4367bdf7c54f75fc0907f0` + EXACTLY ONE delta class (60 bytes
in two declared windows: 8B trampoline head + 52B dead-cave ARM wrapper).

**Verifier**: `verify_r224.py` 14-check-class law vs r222 — ALL PASS rc=0
(logs/verify_r224.txt). Checker: `offline_check_phase299.py` — see STATUS for the
one-shot transcript citation.

## T1 — decode FIRST (r219.elf 27e6aa3a3618f75cf66c61eebd9a0e8e; valid for r222:
r222 differs from r219b only in cave 0x30BEC..0x30C0C + vector word, asserted
byte-level in verify + checker)

### (a) Entry decode — all facts re-derived fresh (logs/t1_decode_r224.txt sections B1/B2)
- `__wrap_memset`/`__rt_memset` **0x70038F48** (ARM, symtab alias pair confirmed):
  - `0x70038F48: ff3001e2 and r3, r1, #0xff` — displaced insn #1 **VERIFIED**
  - `0x70038F4C: 0210a0e1 mov r1, r2` — displaced insn #2 **VERIFIED**
  - `0x70038F50: push {r0, lr}`; `orr r2` fill-byte expansion ×2
  - `0x70038F5C: bl #0x70038F7C` — internal call; target = symtab `_memset_8`
    (dispatch wording resolved: the bl is AT 0x70038F5C and TARGETS _memset_8 @0x70038F7C)
  - `0x70038F60: pop {r0, lr}` (= 0x70038F60, the r219b fault-PC word); `bx lr`
- Fall-in check: word @0x70038F44 = `0xE12FFF1E` = `bx lr` terminator (memcpy-family
  tail) → **NO fall-through into the entry**; byte-level + disasm evidence in log B3.
- Family block: `__aeabi_memset` @0x70038F68 (`and r3,r2` → orr×2 → `b 0x70038F7C`),
  `__rt_memclr` @0x70038F78, worker `_memset_8` @0x70038F7C.

### (b) Route census into the memset family (full executable space, 293,903 sites,
spec-correct S:I1:I2 decode; every reported site capstone-validated; log D):
| route | count | entry | LR at entry |
|---|---|---|---|
| Thumb `blx` veneerA 0x3FA3D0 (ARM `ldr pc` → literal 0x70038F48) | **3666** (3607 blx + 59 ARM bl) | 0x70038F48 | Thumb ret\|1 / ARM ret — veneer `ldr pc` never writes LR |
| Thumb `blx` veneerB 0x3FB111 (bx pc → ARM ldr pc → literal **0x70038F48**) | 0 callers (orphan veneer; NEW fact: second LR-preserving memset veneer, no callers) | — | — |
| direct Thumb `blx 0x70038F48` | **20** (INTSRAM MAC/L1D/LISR/flc2 paths) | 0x70038F48 | Thumb ret\|1 |
| direct bl/b into MID-ENTRY **0x70038F4C** | **0** | — | patch-break risk ZERO |
| bl/b into body 0x70038F50 | 0 | — | — |
| `__aeabi_memset` 0x70038F68 (incl. ARM-direct U-298-2 class) | **0 static** | — | bypass only via runtime-computed/indirect calls (residual U-299-1, same class as U-r220-2) |
| `_memset_8` 0x70038F7C direct | 2 (the internal bl @0x70038F5C + aeabi tail-b @0x70038F74 — both internal) | — | — |
- Literal xrefs: exactly **2** words == 0x70038F48 (0x3FA3D4 veneerA pool,
  0x3FB118 veneerB pool) — no hidden jump-table entries.
- **Coverage law: 3666 + 20 = 3686 static routes, ALL enter at 0x70038F48 → the 8B
  trampoline covers 100% of static memset routes.** veneerC/veneerD (memcpy, 5700+0
  callers) are a different function — out of family by design.

### (c) Trampoline reachability law (log F)
- bare ARM `b` range = ±(0x7FFFFF×4) = ±32 MB.
- VA delta 0x70038F48 → cave 0x30C0C = **0x7000833C = 1,879,081,788 B ≈ 1.750 GiB**
  ≫ ±32 MB. (Dispatch quoted "~117 MB"; measured exact delta is 1.75 GiB —
  conclusion identical and stronger.)
- **TRAP DOCUMENTED**: img-file delta = 0x789684 − 0x30C4C = 0x758A38 ≈ 7.35 MB —
  WITHIN b range in FILE space; branches execute in VA space → irrelevant.
- **Form used: `ldr pc, [pc, #-4]` absolute-literal veneer** (8B head patch:
  `E51FF004` + word `0x00030C0C`); range-unlimited; LR untouched.
- Return path: wrapper tail `ldr pc, [pc, #-4]` → literal `0x70038F50` (absolute).
- `blx 0x37CA50|1` from wrapper: delta 0x34BE28 ≈ 3.30 MB < 32 MB ✓.

### (d) LR-preserving model — **HOLDS, no STOP**
Trampoline = `ldr pc` (no LR write); both live veneers are LR-preserving (`ldr pc`
/ `bx pc`); callers write LR at their own call insn (`blx` Thumb → LR = Thumb
ret|1; ARM `bl` → LR = ARM ret, bit0 distinguishes caller state). Displaced pair
`and`/`mov` do not touch LR. Therefore at wrapper entry **task LR = caller return**
— code2 = LR is a valid caller-naming datum. **Decode does NOT contradict the
model → no STOP; proceeding to T2 per dispatch.**

### IMG packing law (NEW, required for the INTSRAM patch — probe_img_layout.txt)
The img is NOT a raw ELF slice (falsified: img@ELF-slice offset ≠ elf bytes).
Proven empirically: segments packed contiguously after the 64B header in p_offset
order — PT0 @img 0x40 (VA+0x40 law, the r220/r222-verified law), PT1 @0x750738
(4 B), **PT3 @0x75073C** (filesz 0x42424). Three independent INTSRAM signatures
(0x70038F48+16B, 0x70038DE8+16B, 0x70042000+16B) + PT0 signature all land uniquely
at their predicted offsets; re-proven inside make + verify every run.
→ trampoline img offset = 0x75073C + 0x38F48 = **0x789684**.
Limitation: segments beyond PT3 (VA 0xA00000+, F276D000+) not individually
signature-mapped this phase (sum-of-filesz leaves 0x200 B unexplained); the law is
proven only over the regions this patch touches — non-blocking, recorded.

### Patch-window disjointness (log G — ALL True)
W1 img [0x789684,0x78968C) ∪ W2 img [0x30C4C,0x30C80) are disjoint from: 135 wall
[0x1EB464,+4), 15× EPHY [0x1EC474,+0x1CC), 387 wall [0x476CFE,+2), 529 wall
[0x305BA,+2), 0x2560FC site fn [0x2560BC,+0xAD), vector pool [0x60,+0x1C), r222
cave payload [0x30C2C,+0x20). W2 sits in the spare of the SAME proven-dead region
UL1D_MIPI_MetaGetTpcCW [VA 0x30C0C, VA 0x30C64): deadness re-proven THIS phase
(0 incoming edges, 0 literal xrefs into the window — log D3), complementing the
r220/r222 deadness scans. The 88 B spare holds ORIGINAL DEAD-CODE bytes (not
zeros) — deadness = zero incoming flow, the operative r220/r222 law; all 52
overwritten bytes declared in the make diff enumeration. Live neighbor
UL1D_MIPI_MetaBsiDebug @0x30D10 untouched (wrapper ends VA 0x30C3F).

## T2 — ONE delta class (make_r224.py; capstone-verified encodings —
probe_msr_encoding.txt: `msr APSR_nzcvq,r4 = E128F004` found by brute-force
roundtrip; a bhs typo (0x2AA00002 vs 0x2A000002) was CAUGHT by the capstone
gate and fixed — evidence retained in logs)

**Trampoline @VA 0x70038F48 (8B)**: `ldr pc,[pc,#-4]` + `.word 0x00030C0C`.

**ARM wrapper @VA 0x30C0C (52B, img 0x30C4C)**:
```
0x30C0C push {r4}            ; E92D0010
0x30C10 mrs r4, APSR         ; E10F4000
0x30C14 cmp r0, #0x1000      ; E3500A01
0x30C18 bhs 0x30C28 (pass)   ; 2A000002
0x30C1C mov r1, lr           ; E1A0100E  capture: code2 = task LR = CALLER RETURN
0x30C20 blx 0x37CA50|1       ; FA0D2F8A  kal_fatal_error_handler_int: code1 = r0 = dst
0x30C24 b .                  ; EAFFFFFE  unreachable (fatal never returns: r220/r222)
0x30C28 msr APSR_nzcvq, r4   ; E128F004  pass: flags restored
0x30C2C pop {r4}             ; E8BD0010
0x30C30 and r3, r1, #0xff    ; E20130FF  displaced #1 (verbatim)
0x30C34 mov r1, r2           ; E1A01002  displaced #2 (verbatim)
0x30C38 ldr pc, [pc, #-4]    ; E51FF004
0x30C3C .word 0x70038F50     ; return to original entry+0x08 (push {r0,lr})
```
**Pass-path exactness**: r0–r3 never touched; r4 pushed-before-any-clobber and
popped; flags saved via MRS before the only flag-setting insn and restored via MSR;
stack +4/−4 transient and balanced; LR never written on the pass path. Net state at
the jump to 0x70038F50 = byte-for-byte the original entry state.
**Guard semantics**: fires only when dst < 0x1000 — i.e., a memset whose first
store would have hit vector-pool/page-0 (r220 measured FAR=0x15 = page-0 WRITE
permission fault, page non-writable) — the bug class itself; every legitimate
memset dst in this image is ≥ 0x3057A. No false-positive class exists: any
r0<0x1000 memset would have faulted at r219b/r222 already.
**r222 deltas KEPT VERBATIM**: vector word 0x00030BED, cave payload 32B
[0x30C2C,0x30C4C), all walls, pool words — asserted byte-identical (verify checks
7/8/11/12/13/14).
**Byte-diff enumeration BEFORE flash**: 60 diffs, all printed with old→new values
in logs/make_r224.txt (W1: FF30 01E2 0210 A0E1 → 04F0 1FE5 040C 3070; W2: all 52
dead-code bytes → wrapper).
**Expected code2 range**: Thumb caller return VA|1 of any memset call site —
observed .text Thumb sites span ~0x1000..0x7003xxxx; LSB=1 for Thumb callers
(3686/3686 static memset routes are Thumb-callable; 59 ARM-bl veneerA callers
yield bit0=0 ARM returns). Expected soak read: type(6) with **code1=21** (dst=0x15
invariant preserved — the guard sees the same r0 the fault would have used) and
**code2 = Thumb .text VA naming the faulting caller** (decimal → &~1 → symtab).
type(6) gone entirely = wrap-entry-specific anomaly → document + adjudicate
(r220 vector-word capture cave remains as the fallback abort channel for any
non-memset abort). Any other code1 = fault moved = adjudicate.

## T3 — verification
`verify_r224.py` (14-check law vs r222): md5, size, hdr64/tail236 identity, diff
count 60 confined to W1∪W2, vector word + 7 sibling pool words, trampoline capstone
+ literal, wrapper capstone + RAW-FIELD branch arithmetic (bhs target, blx
target=0x37CA51 Thumb, ldr literal=0x70038F50), displaced pair verbatim inside the
wrapper, r222 cave law intact (save-order/FAR/DFSR/code1/code2/bl/b.w), walls
re-derived from r219.payload.bin (135 @0x1EB424, 15 EPHY, 387 @0x476CBE, 529
@0x3057A), whole-image identity outside W1∪W2. ALL PASS rc=0.

**Worked paper example (real Thumb caller → code2 → symtab)**: Thumb site
`blx 0x3FA3D1` @VA 0x1DC8E2 (containing `emm_errc_data_req_adt_translator+0x1E`,
capstone-validated; EMM/ERRC neighborhood = plausible t~300s class). At fault:
task LR = 0x1DC8E7 (Thumb ret|1) → kernel prints **`code 2 = 1951975`** → decode
1951975 & ~1 = **0x1DC8E6** → symtab body lookup = `emm_errc_data_req_adt_translator+0x22`.

## Rollback / anchors (unchanged)
r219b `f85ff9a5` + DB `1ca5dce3`; r220 `feebb97d` staging; r222 `0bd92905`
currently ON DEVICE + /sdcard staging — one-swap fallback. DB law: r224 keeps the
PAIRED DB UNCHANGED (payload-only delta).

## Residual unknowns
- **U-299-1**: runtime-computed/indirect calls into `__aeabi_memset` 0x70038F68
  (or `_memset_8`) bypass the guard — statically ZERO routes (U-298-2 resolved to
  zero at static level); runtime indirection not fully excludable (same class as
  U-r220-2). If type(6) persists with a DIFFERENT code1, this is the first suspect.
- **U-299-2**: the exact printed type(6) classification of the new fatal path
  (guard fires kal_fatal directly; r220-calibrated code1/code2 verbatim-decimal
  law applies; the exception "ee" state may differ from the data-abort cycle).
- **U-299-3**: img packing law beyond PT3 (0x200 B slack in filesz sum) —
  regions untouched this phase; limitation recorded.

## LAWS held
ZERO device contact (phone untouched on r222 0bd92905 + DB 1ca5dce3); ZERO server
contact this phase; zero tree writes; every claim cites real tool output
(logs/t1_decode_r224.txt, logs/probe_img_layout.txt, logs/probe_msr_encoding.txt,
logs/make_r224.txt, logs/verify_r224.txt, checker transcript).
