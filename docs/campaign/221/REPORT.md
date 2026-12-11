# phase-296-r221-write-dst-fix — REPORT (analysis-only, NO img)

Claim: opencode, 2026-11-09 02:02 UTC (D:/htc-modem/modem-ver-221/CLAIMED_phase296.txt).
Dispatch: INBOX.md top 2026-11-08 17:2x (phase-296-r221-write-dst-fix).
Outcome per dispatch law T1/T2: **T1 cannot statically name the faulting site →
T2 NOT executed. This phase delivers analysis + r221 options card only. NO
r221.img, NO make_r221.py, NO verify_r221.py — the blind-patch class is barred
by the phase-294-A rejection precedent.**

---

## 1. Inputs (md5-verified)

| artifact | md5 | note |
|---|---|---|
| modem-ver-219/r219.elf | 27e6aa3a3618f75cf66c61eebd9a0e8e | T1 census target (dispatch-mandated; r220 is byte-identical outside the 2 declared capture regions) |
| modem-ver-219/r219b.img | f85ff9a545907e10f36040ca5f7a5d57 | rollback anchor |
| modem-ver-220/r220.img | feebb97d95391a33f5b917deead3347c | on-phone capture build = would-be r221 base (UNTOUCHED) |
| agent-bridge/pulls-218/dmesg_r219b_t1.log | (file cite) | t~306s fault context |

Server contact: READ-ONLY (grep/ls/find only, zero writes, zero builds) —
evidence/t1_tree_grep.txt. Device contact: ZERO.

## 2. Fault model (adjudicated + extended by this phase)

r220 soak (Hermes verdict, STATUS 17:2x): repeating exception, code1=21=FAR
0x15 verbatim, code2=2061=DFSR 0x80D (SD=1, WnR=1) = WRITE permission fault,
short descriptor, first at kernel t=296s, repeats each WDT cycle with MD
exception state ee=23d/23f. r219b prints code2=0x70038F60; r220 proves the
underlying access is a memset-family WRITE with dst ≡ 0x15 (page-0 write
permission fault).

Family body re-derived from r219.elf bytes (artifacts/t1_nearnull_census.txt,
"memset family body disasm" section, capstone ARM):

```
__rt_memset / __wrap_memset @0x70038F48
  0x70038F48  and  r3, r1, #0xff
  0x70038F4C  mov  r1, r2
  0x70038F50  push {r0, lr}
  0x70038F54  orr  r2, r3, r3, lsl #8
  0x70038F58  orr  r2, r2, r2, lsl #16
  0x70038F5C  bl   0x70038F7C        ; worker (_memset_8)
  0x70038F60  pop  {r0, lr}          ; <<< r219b code2 datum
  0x70038F64  bx   lr
```

Nuance recorded as residual unknown U-296-1 (below): __rt_memset has NO inline
store at +0x18; the pop is exactly the LR value left by `bl worker`. Under the
adjudicated write-class reading, the r219b code2 datum 0x70038F60 is most
consistently explained as the faulted context's LR (the return slot inside
__rt_memset after the worker call), while the faulting store sits inside the
worker (0x70038F94..0x70038FA8 strb/strh class) writing dst=0x15. This is an
inference, not a proof (handler datum selection is closed code); it does not
change the adjudicated class or the census conclusion.

## 3. T1 census (near-null dst caller hunt) — scripts + artifacts

Substrate: phase-294 boundary-aware census law (p294_t1_census_v2.py), extended
in scripts/p296_t1_nearnull_census.py:
- family: 26 entries (memset/memclr/memcpy symbols incl. veneers
  0x3FA3D0/0x3FAC30/0x3FB111/0x3FB43D); callable-veneer chain law unchanged.
- sites checked: 5,465 Thumb bl/blx + 103 ARM bl/blx into the family.
- provenance walk: boundary-terminated (callsites, 16/32-bit branches, cbz,
  push/pop, bx, ldr32), value-tracking decoder (ldr-literal, movs/adds/subs
  imm8/imm3, T3 mov.w/add.w/sub.w imm12, adr, stack adds, mov reg, zeroing
  idioms), + ARM-side fixed-width walk.
- hunt window: literal r0 ∈ [0x00, 0x40], prime 0x15; secondary class:
  computed dst = unknown-base + imm ≤ 0x40.

Ground truth: scripts/p296_t1_verify.py re-adjudicates every pattern hit with
capstone coherent streams ending exactly at the family bl (phase-294 v1
misattribution law applied hard).

### Results (artifacts/t1_nearnull_census.txt, t1_verify_windows.txt, t1_movw_scan.txt)

1. **Literal near-null dst class: EMPTY.** 130 pattern hits, 0 confirmed,
   130 rejected. Rejected final-r0 classes: POINTER 54, UNKNOWN 47, STACK 17,
   LITERAL-other 12 (0x6c50a3, 0x6f1c4a, 0xf44f2704, 0xf296552a classes =
   pool-walk artifacts of the census net, correctly rejected by ground truth).
2. **movw r0,#imm≤0x40 → family bl: 0** (completeness scan).
3. **Computed base+0x15 class: 7 sites**; 2 are stack-based (excluded),
   4 are object-base sites, of which 3 have a smaller first-through-base write
   (+4 / +0x14) that would fault at FAR=0x4/0x14 first, and 1
   (errc_mob_imim_sby_set_mim_tbl) has wraparound arithmetic able to yield
   exactly 0x15 with a garbage index/pointer. Full card:
   artifacts/t1_candidates_0x15.txt.
4. **Pointer-loaded dst class: statically unnameable** (dst value is runtime
   memory; a corrupt composed-table pointer == 0x15 matches FAR exactly);
   blx-register indirect family calls share this residual unknown.

### Closed-lib evidence (server READ-ONLY, evidence/t1_tree_grep.txt)

All four object-base +0x15 candidates have NO source in the active tree
(/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24):
errc_mob_imim_sby_set_mim_tbl (closed liberrc.a), CEmmRatChg::sndSecRatIdleUg2eCompInd
and CEmmSv::sndActivationReq (closed libemm.a), eval_emm_authenticate_ind_handler
(no tree hit), l4c_sim_authenticate_req (header-only + closed libl4.a). Same
closed-stack pattern as walls 387/529 (phase-292).

### t~300s path cross-reference (dispatch T1 requirement)

- phase-294 T1 census (17 boundary-verified INTSRAM dst-literal sites,
  DRV_Set_* / Crlc_IsRabOrNonCommonRbActive): all dst 0x7004xxxx-0x7006xxxx —
  NOT near-null; cross-ref negative (different fault class).
- pulls-218/dmesg_r219b_t1.log t~306s: fault surfaces as "MD exception timer!
  ee=23f" + EX-log print — the MD exception state machine context, consistent
  with the RF-power-on/network-init stage (post SIM/phonebook init).
- C3 (errc_mob_imim_sby_set_mim_tbl, LTE RRC idle/mobility) is the only
  enumerated site on a plausible t~300s path; its input table is the
  runtime-composed class our 387/529 return-0 bypasses leave unpopulated
  (phase-292/294 hypothesis) — plausible, NOT provable statically.

## 4. T1 verdict

**The faulting site is NOT statically nameable** with r220's datum set
(FAR/DFSR only). One enumerated arithmetic candidate (C3) + one unnameable
loaded/indirect-dst class. Per dispatch law T2 fires ONLY if T1 names a site;
it does not. **No r221 delta is improvised.** The r221 options card below
defines the decisive capture that WILL name it.

## 5. r221 options card (Hermes adjudicates; opencode builds nothing unbidden)

**OPTION A (RECOMMENDED) — r221 "faulted-register" capture variant, ONE delta
class on the r220 base feebb97d95391a33f5b917deead3347c.** Keep the vector
redirect; extend the cave payload inside the SAME proven-dead region
UL1D_MIPI_MetaGetTpcCW 0x30BEC..0x30C68 (120 B capacity; current payload 24 B)
to print the FAULTED TASK's r0 (the memset dst pointer at fault time — the
cave's own r0 register IS the faulted r0 until overwritten) + a second datum.
Because the abort does not bank r0-r12, the cave sees the faulted values
directly before the stock handler frames them. Payload sketch (~40 B, room
confirmed): save r0/r1/r2/LR first (mov r6,r0 / r7,r1 / r8,r2 / r9,lr), then
the existing FAR(c6)/DFSR(c5) reads, then kal_fatal_error_handler_int with
(r0 = faulted r0, r1 = faulted r2 or LR). Channel calibration is ALREADY
PROVEN by r220: code1 and code2 both print verbatim decimal (21=0x15, 2061=
0x80D). Expected read: code1=0x15 → literal/loaded dst-0x15 class; code1=a
base pointer → which +0x15 site (the base value discriminates C1-C5 by alloc
size/pattern); code1=huge garbage → wraparound class (C3-style table
arithmetic). This mirrors the r206c→r220 law: ONE variable, walls intact,
capture observables grow. Yield: the caller becomes statically nameable →
r222 targeted fix (with the T2 wall-region STOP law applying then).
Risk: one more flash cycle; same deadness-proven cave region reused (r220
T1 evidence stands; the only new bytes live inside the same dead function).

**OPTION B — blind NULL-guard/dst-correct at C1..C5: REJECTED BY LAW** (blind
= phase-294-A rejection precedent; sites are closed-source; only C3 is even
first-write-consistent with FAR=0x15).

**OPTION C — pause**: phone stays on r220 feebb97d + DB 1ca5dce3 (zero 3661119,
Android stable, SIM NOT_READY parity). Zero risk, zero new info; r220's
repeating capture keeps producing FAR/DFSR each WDT cycle.

Wall-region check (T2 precondition, recorded for the future fix): none of the
enumerated candidate addresses (0x1BF98A, 0x1DC066, 0x2560FC, 0x276CA4,
0x39324A, 0x3E24B0, 0x3E2A1E) lies inside any wall region
(135 @0x1EB424, 15×EPHY_ErrorCheck_* wrappers, 387 @0x476CBE, 529 @0x3057A,
nvram_io.c 1211 source hunk) — disjoint, verified in the checker.

## 6. Residual unknowns

- U-296-1: exact datum semantics of the r219b stock-handler code2 (fault PC vs
  faulted-context LR) — closed code; the LR reading (§2) is inference with
  arithmetic support; does not affect the adjudicated write-class fault model.
- U-296-2: the runtime value of the faulted dst pointer (literal 0x15 vs
  base+0x15 vs wraparound) — resolvable only by Option A capture.
- U-296-3: blx-register indirect calls into the memset family (dynamic
  dispatch) are uncensused by design — same risk class as phase-294 U-r220-2.

## 7. Deliverables (this folder)

- CLAIMED_phase296.txt, REPORT.md (this file), index.json
- scripts/: p296_t1_nearnull_census.py, p296_t1_verify.py
- artifacts/: t1_nearnull_census.txt, t1_verify_windows.txt,
  t1_candidates_0x15.txt, t1_movw_scan.txt
- evidence/: t1_tree_grep.txt (server READ-ONLY greps)
- logs/: 00_md5s.txt (+ offline_check transcript after ALL writes)
- offline_check_phase296.py (checker; rc=0 = all gates green)
- NOT delivered (by law): r221.img, make_r221.py, verify_r221.py

## 8. Laws held

Zero device contact (no adb/COM/reboot; phone untouched on r220 feebb97d +
DB 1ca5dce3). Server READ-ONLY (grep/ls/find; zero tree writes, zero builds).
Every claim cites real tool output (scripts + artifacts listed above; census =
5,568 sites re-deriving the 26-entry family from r219.elf bytes; ground truth
= capstone streams; fault-model disasm = capstone ARM on ELF bytes).
