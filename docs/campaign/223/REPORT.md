# phase-298-r223-targeted-guard — T1 STOP REPORT

**Dispatch**: INBOX.md top 2026-11-08 18:3x (Hermes; r222 capture decisive: code1=21 =
faulted dst=0x15 EXACT, code2=0 = faulted r2 consumed, length fingerprint inconclusive).
**Folder**: D:/htc-modem/modem-ver-223/ (claimed first per house law, CLAIMED_phase298.txt).
**Outcome**: **T1 STOP — the decode CONTRADICTS the C3 model. NO r223.img (dispatch STOP
law: "if decode contradicts C3, STOP + document + options card, never improvise").**
T2 (guard patch) and T3 (verify) are MOOT and were NOT executed.

---

## T1 decode chain (all on D:/htc-modem/modem-ver-219/r219.elf md5 27e6aa3a3618f75cf66c61eebd9a0e8e, verified at claim time; artifact artifacts/t1_decode_2560fc.txt)

### 1. The shape EXISTS at 0x2560FC — but it is the MEMCPY family, and the arithmetic differs from the census card

Function: `errc_mob_imim_sby_set_mim_tbl` symtab 0x25607D|1, st_size 172, body VA
0x25607C..0x256128. Capstone full-function decode (artifact):

```
0x2560C4: cmp r5, #7 ; bls 0x2560D6      ; sole guarded entry to the block (r5 in 0..7)
0x2560D6: mla  r0, r9, r5, r8            ; r9 = 0xd4 (const @0x2560A2), r5 = row idx (<=7),
                                         ; r8 = table base from caller (r8 = r3 @0x2560A8)
0x2560DC: strh.w r2, [r0, #0xe8]         ; ---- pre-stores THROUGH the same base ----
0x2560E2: strb.w r2, [r0, #0xea]
0x2560E8: strb.w r10,[r0, #0xec]         ; r10 = 0xf6 (const @0x2560AA)
0x2560EC: strb.w r2, [r0, #0xed]
0x2560F0: adds r0, #0xe0
0x2560F4: cbnz r3, 0x256100              ; flag set -> SKIPS the copy (loop continue)
0x2560F6: adds r0, #0x15
0x2560F8: adds r1, r4, #4 ; movs r2, #0x3f
0x2560FC: blx  #0x3fac30                 ; THE CALL SITE (4B a4f198ed; r222.img == elf bytes)
```
Veneer 0x3FAC30 = ARM `ldr pc,[pc,#-4]` -> literal 0x70038DE8 =
`__aeabi_memcpy/__rt_memcpy/__wrap_memcpy` — **the memcpy family, not memset**
(the phase-296 census card called it "memset 63"; family-membership imprecision, does
not change the analysis: first faulting store is at dst either way).

### 2. Arithmetic ground truth (dst == 0x15 through this block)

dst at blx = (M + 0xe0 + 0x15) mod 2^32 where M = mla result. dst == 0x15 requires
**M == 0xFFFFFF20** (0x15 - 0xF5 mod 2^32). The phase-296 census card claimed
"mla == 0xFFFFF720" — **arithmetically wrong** (0xFFFFF720 + 0xF5 = 0xFFFFF815, no wrap).

With M = 0xFFFFFF20, the FOUR pre-stores execute BEFORE the adds and BEFORE the family
call, targeting VAs (M+0xE8)&0xFFFFFFFF = **0x00000008**, (M+0xEA) = 0x0A, (M+0xEC) =
0x0C, (M+0xED) = 0x0D — all in page 0. r220 measured FAR = 0x15 = DFSR 0x80D page-level
permission fault on write, i.e. **page 0 is mapped and NOT writable**. Therefore:

- **Page 0 non-writable (measured)**: the first pre-store `strh.w r2,[r0,#0xe8]` faults
  FIRST with FAR = 0x8 and abort-entry r0 = M = 0xFFFFFF20 — the r222 capture would have
  printed code1 = 4294967072, not 21. Contradiction.
- **Page 0 writable (counterfactual)**: nothing in the block faults at all — the memcpy
  at 0x15..0x53 stays in the same writable page. Contradiction with measured fault.

No register choice rescues it: for every store in the pre-store set, FAR = 0x15 pins M
to a unique value, and abort-entry r0 (= M, or r10 for the +0xEC store where r10 = 0xf6
const) never equals 0x15 simultaneously. The measured pair (FAR=0x15, family-entry
r0=0x15) is **unreachable through this function**.

### 3. No escape route (exhaustive edge + data census, artifact)

- Branch edges into the pre-store-free tail [0x2560F0, 0x256100): **NONE** — T16B/T32BL
  raw sweep over the entire 9 MB payload + full-function capstone + function-raw sweep.
- Branch edges into the pre-store sub-block [0x2560D6, 0x2560F0): exactly ONE — the
  guarded `bls 0x2560C6 -> 0x2560D6` (the straight-line route already ruled out above).
- Literal/jump-table words referencing [0x2560D6, 0x256100): **NONE** (payload + all
  ELF PT_LOAD segments).

### 4. Site placement (dispatch T1 requirement) — PASS

`errc_mob_imim_sby_set_mim_tbl` body [0x25607C, 0x256128) and the call site
[0x2560FC, 0x256100) are DISJOINT from: 135 @0x1EB424+4, all 15 EPHY wrappers
0x1EC434..0x1EC600 (symtab-derived), 387 @0x476CBE+2, 529 @0x3057A+2, the capture cave
UL1D_MIPI_MetaGetTpcCW [0x30BEC, 0x30C64). 1211 is a SOURCE-level wall (nvram_io.c,
tree-side, no binary region in the img). Checker-gated in offline_check_phase298.py.

---

## VERDICT

**C3 = errc_mob_imim_sby_set_mim_tbl @0x2560FC is EXONERATED by decode + measurement.**
The phase-296 census "uniquely selects C3" conclusion rested on (a) a wrong wraparound
constant (0xFFFFF720 vs the correct 0xFFFFFF20) and (b) missing that the block's own
+0xe8..+0xed pre-stores go through the SAME wrapped base and fault first at VA 0x8.
The r220/r222 datums (first-fault FAR=0x15, family-entry r0=0x15, consumed r2=0) cannot
be produced by this site under any M or entry route. The planned r223 guard would be a
blind patch on a provably non-faulting site (phase-294-A rejection precedent) — **STOP
law fires**. The real faulting site remains the phase-296 residual class: a family call
whose entry r0 = 0x15 with no earlier faulting same-base store (loaded/indirect dst, or
a site outside the enumerated +0x15 census — the C3 arithmetic exclusion also
invalidates the census's C1/C2/C4/C5 exclusions' shared assumption set only insofar as
it relied on C3 being the sole survivor; the other candidates remain individually
excluded by their own first-write evidence).

## T2 / T3: MOOT — NOT executed (no img, no make_r223.py, no verify_r223.py — by law)

---

## OPTIONS CARD (Hermes adjudicates; opencode executes nothing on device)

**(A) RECOMMENDED — r224 wrap-entry capture, ONE delta class on the r222 base
0bd92905fe4367bdf7c54f75fc0907f0, caller-naming datum.**
The decisive fact: Thumb callers reach the memset family via `blx veneer`, and every
memset Thumb veneer (e.g. 0x3FA3D0 -> 0x70038F48, artifact
t1_wrap_entry_decode.txt) is an ARM `ldr pc,[pc,#imm]` — a PLAIN JUMP that does NOT
touch LR. Therefore at `__wrap_memset/__rt_memset` **0x70038F48 entry** (ARM; PT3 file
offset 0x768000+0x38F48; the r219b fault-PC datum 0x70038F60 = its `pop {r0,lr}`
epilogue proves this entry is ON the faulting path), task LR still holds **the caller's
return address**. Patch class: 4-byte ARM `b` trampoline at 0x70038F48 head (displaced
insns `and r3,r1,#0xff; mov r1,r2` — 8B, decoded in artifact) into a dead-cave wrapper:
`cmp r0,#0x1000 / bhs pass / blx 0x37CA51 kal_fatal(code1=r0=dst, code2=LR=CALLER
RETURN) / pass: execute displaced insns / b 0x70038F50`. Everything else on the r222
base VERBATIM (vector word + r222 cave + walls). Expected soak read: next type(6) cycle
code1 = 21 (dst) and **code2 = a Thumb .text VA -> symtab names the faulting caller**
-> the r225 targeted guard becomes evidence-based and legal. Risks: (i) the head branch
sits on every memset (global hot path) — trampoline must be byte-exact; (ii) an
ARM-direct caller into `__aeabi_memset` 0x70038F68 would bypass the wrap (residual
U-298-2); (iii) INTSRAM-file byte patching is a new region class — mechanically
identical byte-level surgery, runtime loads INTSRAM from PT3 offset 0x768000.

**(B) FALLBACK — r224-simple datum swap inside the EXISTING 32B cave (2B: `mov r1,r8`
-> `mov r1,r9`).** Prints faulted LR_abt = faulting-instruction+4 = a family-internal
PC. Confirms WHICH family member faulted (worker identity); does NOT name the caller.
Lowest risk, lowest yield.

**(C) PAUSE on r222 0bd92905 + DB 1ca5dce3.** Capture keeps firing every WDT cycle;
zero new information per cycle without a change.

---

## Residual unknowns

- **U-298-1**: the actual faulting family caller remains unnamed (loaded/indirect dst
  class, or a site outside the phase-296 +0x15 census). r222 datums (entry dst=0x15,
  consumed len=0) stand as ground truth.
- **U-298-2**: ARM-mode direct callers into `__aeabi_memset` bypassing the
  wrap-memset entry — would evade the option-A capture.
- **U-298-3**: the caller's original length argument (pre-consumption) is unobtainable
  at abort time; obtainable at the wrap entry (r2) if a future capture ever needs it
  (LR is higher-value; option A spends code2 on LR).

## Laws held end-to-end

ZERO device contact (no adb/COM/reboot; phone untouched on r222 0bd92905 + DB
1ca5dce3). ZERO server contact (all analysis local on r219.elf 27e6aa3a + r222.img
0bd92905). No builds, no tree writes. Every claim cites real tool output (scripts
t1_decode_2560fc.py + t1_wrap_entry_decode.py; artifacts t1_decode_2560fc.txt +
t1_wrap_entry_decode.txt; checker offline_check_phase298.py). One folder law. Rollback
anchors intact: r219b f85ff9a5 + DB 1ca5dce3; r220 feebb97d one-swap fallback; r222
staging on /sdcard.
