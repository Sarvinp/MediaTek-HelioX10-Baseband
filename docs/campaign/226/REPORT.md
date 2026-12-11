# REPORT.md — phase-301-r225-sim-entry-guard

Folder: D:/htc-modem/modem-ver-226/ (CLAIMED_phase301.txt first, per house law)
Date: 2026-11-08 20:5x — executor: opencode (zai/glm-5.3-flash)
Dispatch: INBOX 2026-11-08 20:4x TOP (phase-301-r225-sim-entry-guard, adjudication 20:4x;
phase-300 Option B ACCEPTED by Hermes-verified adjudication, 30/0 GREEN offline re-run)

## Deliverable

| artifact | md5 | size |
|---|---|---|
| **r225.img** | **863a83ce75bef9fef32a478014ca8a8e** | 9001272 B |
| base r224.img (ON DEVICE + /sdcard staging) | c396cd05f5e6d13c9d53e293a4c15c76 | 9001272 B |
| PAIRED DB | **1ca5dce3 — UNCHANGED (payload-only law)** | — |

EXACTLY ONE new delta class on the r224 base: entry-guard on
`sim_read_service_table` VA **0x4E2278** (symtab `0x4E2279|1`, st_size 0x168,
re-derived from r219.elf 27e6aa3a3618f75cf66c61eebd9a0e8e).

## T1 — decode (GNU objdump authority + capstone cross-check)

Decoder: `arm-none-eabi-objdump` (GNU Binutils 2.38) on 172.16.150.217 via ssh
stdin pipe through a self-cleaning /tmp scratch file (created + removed inside one
ssh session; ZERO persistent server writes, ZERO tree writes; local Strawberry
objdump 2.17.50 has no ARM target — documented). Logs: `logs/t1_objdump_prologue.out.txt`,
`logs/t3_objdump_r225_tramp_wrapper.out.txt`.

Prologue [0x4E2278,+16) (`logs/t1_objdump_prologue.out.txt`):

```
4e2278: b5f0  push {r4, r5, r6, r7, lr}   <- displaced insn 1 (2B)
4e227a: b089  sub sp, #36                 <- displaced insn 2 (2B)
4e227c: 2500  movs r5, #0                 (stays at entry+8 — NOT displaced)
4e227e: ae08  add r6, sp, #32             (stays at entry+10)
4e2280: 4604  mov r4, r0                  (phase-300's sole pre-fault def)
```

- Displaced pair = **4 B** (two Thumb-1 16-bit insns), push-class as the dispatch
  expected; position-independent (no PC-relative operand; capstone cross-check True).
  The dispatch's "displaced 8B" = the HEAD PATCH WINDOW [0x4E2278,+8); only 4 B of it
  actually changes and pass returns to entry+8.
- Fall-in: NONE — previous function ends `b.w 0x4e2090` @0x4E226E + `bf00` nop +
  literal pool.
- img==elf law at the head: r224.img[0x4E2278,+16) == r219.elf bytes (r224 touched
  neither).

### Head trampoline — in-range b.w, capstone+objdump proven

- VA arithmetic: b.w at 0x4E2278, PC = 0x4E227C, target 0x30C40 → offset =
  −4,920,892 B = **4.69 MiB**, inside Thumb-2 b.w ±16 MiB. (Dispatch quoted
  "~1.9 MB"; MEASURED exact delta = 4,920,892 B. Conclusion identical: in range.
  The img-file delta 0x4B1638 = 4.69 MB is a red herring; branches run in VA space
  — trap documented per phase-299 law.)
- Encoding: `4ef7e2b4` (hw1 0xF74E, hw2 0xB4E2) — capstone `b.w #0x30c40`,
  objdump `b.w 0x30c40`, raw-field J1/J2/I1/I2 arithmetic re-computed in
  make_r225.py + verify_r225.py (both assert ENTRY+4+off == 0x30C40).
- head bytes +4..+8 stay ORIGINAL (`002508ae`) — zero risk to a 0x4E227C
  mid-entry edge (census: none exist, below).

### Entry census — phase-300 "zero static callers" claim FALSIFIED (recorded)

Linear-reach-validated static edges into ENTRY 0x4E2278/79 in the r224 base
(executable space PT0+PT3; every candidate re-validated by capstone linear
disasm from the containing function start):

| site | function | insn | return LR (code2 candidate) |
|---|---|---|---|
| 0x4E39AE | `sim_get_ps_info+0x9E` | `bl #0x4e2278` | 0x4E39B3 → sim_get_ps_info+0xA2 |
| 0x4E8DA6 | `sat_procomm_refresh+0x37A` | `bl #0x4e2278` | 0x4E8DAB → sat_procomm_refresh+0x37E |
| 0x4ECE7E | `sat_file_change_ind_handler+0x2A` | `bl #0x4e2278` | 0x4ECE83 → sat_file_change_ind_handler+0x2E |

- MID-ENTRY targets 0x4E227C/7D/7E/7F: raw 0, REAL 0 → head patch SAFE.
- Literal words equal to any head target: 0.
- **This census falsifies the phase-300/Hermes claim "ZERO static BL/BLX/B.W +
  ZERO literal xrefs into 0x4E2278/79 whole-image"** (real tool output, r224.img ==
  r219b in this region; a naive 16-bit-only or odd-target-only scan misses Thumb `bl`
  to the even `$t` marker 0x4E2278).
- Guard design UNAFFECTED: an ENTRY guard covers static AND indirect callers by
  construction. The soak code2 will name whichever caller actually faults — one of
  the 3 static LRs above (kernel prints `code 2 = 5126579 / 5120706+...` decimal), or
  an unknown indirect VA from the phase-300 msg-id dispatch path. Both reads are
  decisive for r226.

## T2 — wrapper placement + deadness census

First candidate window [VA 0x30C40, 0x30C64) (36 B spare after r224 W2 wrapper,
which ends VA 0x30C40 = img 0x30C80; live UL1D_MIPI_MetaBsiDebug @0x30D10
untouched; hard law: never spill past 0x30C64).

**Fresh deadness census on the r224 base (mandatory, passed):**
- Incoming branch candidates into the window (all classes: Thumb BL/BLX/B.W/
  B<cond>.W + Thumb-1 B/B<cond> + ARM B/BL/BLX, whole executable space):
  **raw 1 candidate → validated FALSE** (linear-reach capstone: the "b @0x30AD0"
  is the first halfword of `pop.w {r0..r8, pc}` — a tail-return epilogue, NOT an
  edge). REAL edges: **0**.
- Literal words in window range (even + Thumb|1 forms), executable space: **0**.
- Whole-image u32 scan (every 4-byte position of the entire img file): **0**.
- Fall-in from below: none — r224 W2 wrapper tail is `ldr pc,[pc,#-4]` (absolute
  jump, no fallthrough).

**Wrapper (32 B Thumb, VA 0x30C40..0x30C5F, 4 B slack, no spill):**

```
30c40: b410       push {r4}                ; scratch for flag save
30c42: f3ef 8400  mrs r4, CPSR(apsr)
30c46: f5b0 5f80  cmp.w r0, #4096(0x1000)  ; this_sim >= 0x1000 = valid ptr
30c4a: d202       bcs.n(bhs) 0x30c52       ; pass
30c4c: 4671       mov r1, lr               ; capture: code2 = task LR = caller return
30c4e: f34b feff  bl 0x37ca50              ; kal_fatal_error_handler_int(r0=this_sim
                                           ;  expect 0 -> code1, r1=LR -> code2)
30c52: f384 8800  msr CPSR_f(apsr_nzcvq), r4 ; pass: restore caller flags
30c56: bc10       pop {r4}
30c58: b5f0       push {r4, r5, r6, r7, lr}  ; displaced pair, byte-verbatim
30c5a: b089       sub sp, #36                ; displaced pair, byte-verbatim
30c5c: f0b1 b310  b.w 0x4e2280               ; return to original entry+8
```

GNU objdump authority re-disasm of the DEPLOYED r225.img bytes confirms every
line (`logs/t3_objdump_r225_tramp_wrapper.out.txt`; objdump names APSR as
CPSR / CPSR_f and BCS==BHS — same encodings, documented).

**Pass-path exactness (r0-r3 + flags + stack + LR preserved):**
- push {r4}/pop {r4} balanced inside the wrapper before the displaced insns run —
  the displaced `push {r4-r7,lr}` + `sub sp,#36` execute at the ORIGINAL entry SP,
  so the callee's own frame and every pop/bx lr return are byte-exact.
- cmp only touches flags; msr APSR_nzcvq restores the caller flags before the
  displaced insns (push/sub-sp do not set flags) → flags at 0x4E2280 identical.
- LR never written on the pass path (b.w does not touch LR) → identical.
- r0-r3 untouched; r4 pushed/popped; r5-r12 never touched.
- Capture path: r0 (this_sim, expect 0) → code1; LR → code2; bl sets LR (safe —
  fatal). kal_fatal never returns (soak-proven r220/r224 repeating-WDT type(6)).
  If it EVER returned, the fallthrough is the pass path with saved-flags/saved-r4
  intact = a benign pass continuation (documented; no `b .` sentinel needed, which
  is what makes the 32 B fit possible).

**Encoding provenance:** probe script `scripts/probe_thumb_encodings.py` — the
round-trip caught two wrong hand encodings (cmp.w needs the ThumbExpandImm ROR
form `F5B0 5F80` for 0x1000; msr needs `F384 8800` for APSR_nzcvq) — all
encodings then locked in only after capstone agreement; final deploy bytes
re-verified by GNU objdump.

## Byte-diff enumeration (34 total: H1 4 + W3 30)

- H1 head [img 0x4E22B8,+4): `f0 b5 89 b0` → `4e f7 e2 b4` (b.w trampoline).
- W3 wrapper [img 0x30C80,+32): 30 of 32 bytes change; img 0x30C8D (0x46) and
  0x30C93 (0xF3) coincide with the original dead bytes — documented, harmless.
- Everything else: byte-identical to r224 (header64, tail236, vector word 0x30 =
  0x00030BED, r222 cave payload 32 B, r224 W1 trampoline 8 B @img 0x789684, r224
  W2 wrapper 52 B @img 0x30C4C, all 18 wall bytes 135/15EPHY/387/529, pool words).

## T3 — verification

- `verify_r225.py`: **ALL 17 checks PASS, rc=0** (0/0b/0c constants+packing-law+
  windows, 1 md5, 2 size, 3/4 header/tail, 5/6 diff law, 7/8 vector+pool, 9
  trampoline + head-tail original, 10/10b wrapper semantics + displaced pair,
  11/12 r222 cave law, 13 walls re-derived, 14 whole-image identity + keeps, E
  worked example).
- `offline_check_phase301.py`: one-shot gate — see below.
- GNU objdump authority on deployed bytes: match (logs/t3_objdump_r225_tramp_wrapper.out.txt).
- Worked paper example (T3 law): static caller `bl #0x4e2278 @0x4E39AE`
  (sim_get_ps_info+0x9E) → LR = 0x4E39B3 → kernel prints `code 2 = 5126579`;
  decode 5126579 & ~1 = 0x4E39B2 → symtab: **sim_get_ps_info+0xA2**.

## Expected Hermes soak read (r225, paired DB 1ca5dce3)

- **NEW type(6), code1 = 0 (this_sim == NULL confirmed) + code2 = Thumb VA** →
  decode VA → symtab names the faulting caller:
  - 5126579 (0x4E39B3) → sim_get_ps_info+0xA2 — STATIC caller, r226 fix inside
    sim_get_ps_info NULL-ctx path (thunk-init family — phase-246/260 history).
  - 5120707-ish 0x4E8DAB → sat_procomm_refresh+0x37E — static caller.
  - 0x4ECE83 → sat_file_change_ind_handler+0x2E — static caller.
  - any other Thumb VA → the INDIRECT caller (msg-id dispatch path) — the
    phase-300 Option-B target; r226 targeted fix is evidence-based.
- **OLD r224 fire (code1 = 21, code2 = 5120683 = 0x4E22AB inside
  sim_read_service_table) should VANISH** — the entry guard fires FIRST (r0 <
  0x1000 at entry) and reports before the memset path can fault.
- **BOTH appearing** = this_sim != NULL at entry but still faults downstream =
  adjudicate (r4==NULL would then need an in-body guard — new card).
- Any other code1 = fault moved = adjudicate.
- Zero type(6) = the indirect caller passes a valid ctx on the soak path — also
  a decisive read (fault was soak-timing dependent).

## Rollback anchors (intact, re-hashed)

- r219b f85ff9a545907e10f36040ca5f7a5d57 + PAIRED DB 1ca5dce3
- r222 0bd92905fe4367bdf7c54f75fc0907f0
- r224 c396cd05f5e6d13c9d53e293a4c15c76 (ON DEVICE + /sdcard staging)
- PAIRED DB for r225: 1ca5dce3 UNCHANGED (payload-only law)

## Laws compliance

- Zero device contact (no adb/COM/reboots): COMPLIANT.
- Server: READ-ONLY except two self-cleaning /tmp scratch files for objdump
  (created + `rm -f` inside the same ssh session; no tree writes, no builds) —
  documented above; local ARM-capable objdump unavailable (Strawberry = i386-only).
- Every claim cites real tool output: md5s (python hashlib), decode (GNU objdump
  + capstone), census (spec-decode + linear-reach validation), verify (17/17),
  offline gates (37/37 PASS).

## Residual unknowns

- U-301-1: which caller (3 static vs indirect dispatch) actually faults — the
  soak code2 answers; all reads documented above.
- U-301-2: runtime reachability of the two coincidental byte-equality positions —
  irrelevant (they are equal BYTES inside an executed wrapper; semantics fully
  determined by the wrapper's own encoding, proven by objdump+capstone).
- U-301-3: kal_fatal return behavior — treated as never-return (soak evidence);
  fallthrough benign either way (documented).

## Files

make_r225.py, verify_r225.py, offline_check_phase301.py, r225.img,
CLAIMED_phase301.txt, index.json, logs/00_md5s.txt, logs/t1_decode_r225.out.txt,
logs/t1_objdump_prologue.out.txt, logs/t3_objdump_r225_tramp_wrapper.out.txt,
logs/make_r225.out.txt, logs/verify_r225.out.txt, scripts/t1_decode_r225.py,
scripts/probe_thumb_encodings.py (diag_gates.py = log-format diagnostic, kept
for provenance).
