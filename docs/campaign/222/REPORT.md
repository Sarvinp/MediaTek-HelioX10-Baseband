# phase-297-r222-faulted-reg-capture — REPORT

Claim: opencode 2026-11-09 (D:/htc-modem/modem-ver-222/CLAIMED_phase297.txt).
Dispatch: INBOX.md top 2026-11-08 18:0x (phase-296 adjudication: option A ACCEPTED).

## 1. Identity

| artifact | md5 | size |
|---|---|---|
| modem-ver-220/r220.img (BASE, on-phone) | feebb97d95391a33f5b917deead3347c | 9,001,272 B |
| **modem-ver-222/r222.img (DELIVERABLE)** | **0bd92905fe4367bdf7c54f75fc0907f0** | 9,001,272 B |
| paired DB (UNCHANGED, payload-only law) | 1ca5dce3... (r219.bplgu, as r220 was flashed) | — |

ONE delta class: the cave payload inside the SAME proven-dead region
UL1D_MIPI_MetaGetTpcCW **VA 0x30BEC..0x30C64** (symtab st_size 120) is
replaced/extended 24B→**32B**; byte-diff vs r220 = **29 bytes**, ALL confined
to [0x30BEC, 0x30C64) (head 2B `push {r4,r5}` + 5 original region bytes
coincide). The vector word VA 0x30 (0x00030BED) is **UNCHANGED**. Every byte
outside the region is byte-identical (whole-image law, checker gate 14).

## 2. Constants (all re-derived from r219.elf 27e6aa3a + r220 bytes)

- stock Data_Abort_ISR 0x517414 | kal_fatal_error_handler_int 0x37CA50
- cave UL1D_MIPI_MetaGetTpcCW 0x30BEC, st_size 120 (end 0x30C64); VEC=0x30
  (Data_Abort_Addr absolute symtab label)
- walls re-derived from r219.payload.bin: 135-bl sole call @0x1EB424,
  15×EPHY_ErrorCheck_* wrappers, 387 @0x476CBE, 529 @0x3057A — all present in
  the r220 base and byte-identical after the r222 write
- deadness re-scan against r220 bytes: 0 branches, 0 literal/pointer words into
  [0x30BEC, 0x30C64); the ONLY entry-valued word in the image is the VA 0x30
  vector slot itself = the r220 DECLARED redirect (excluded by law, cited in
  make_r222.py); 4 arbitrary-window values excluded (non-address constants)
- no wall site intersects the cave region; r220 T1 stop-check respected
  (nothing spills toward live UL1D_MIPI_MetaBsiDebug at 0x30D10..)

## 3. Cave v2 (32B @0x30BEC..0x30C0B, dispatch T1 sketch)

```
0x30BEC  30b4        push {r4, r5}
0x30BEE  0646 0646   mov r6, r0    ; faulted dst  (save order: faulted regs FIRST)
0x30BF0  0f46        mov r7, r1    ; faulted val/src
0x30BF2  9046        mov r8, r2    ; faulted len
0x30BF4  f146        mov r9, lr    ; faulted LR
0x30BF6  16ee 104f   mrc p15,0,r4,c6,c0,0   ; FAR
0x30BFA  15ee 105f   mrc p15,0,r5,c5,c0,0   ; DFSR
0x30BFE  3046        mov r0, r6    ; code1 = FAULTED DST POINTER (decisive)
0x30C00  4146        mov r1, r8    ; code2 = FAULTED LENGTH (site discriminator)
0x30C02  4bf3 25ff   bl 0x37CA50   ; kal_fatal_error_handler_int
0x30C06  30bc        pop {r4, r5}  ; fallback only
0x30C08  e6f0 04b4   b.w 0x517414  ; stock Data_Abort_ISR (r220-verified target)
```

Save-order law honored and checker-gated: the four faulted-register saves
precede the first CP15 read (the abort banks only LR/SP/SPSR — r0-r12 in the
cave ARE the faulted task's values until we touch them).

## 4. Datum law (dispatch T1: "r1 = your choice of faulted r2 or faulted LR — cite which and why")

**Chosen: r1 = faulted r2 (LENGTH).** Rationale:
- faulted LR inside the family only re-derives a family-internal PC (already
  covered by phase-296 U-296-1; LR = 0x70038F60-class, no caller information);
- the LENGTH constants uniquely fingerprint the phase-296 +0x15 candidate card:
  C1 CEmmRatChg::sndSecRatIdleUg2eCompInd len=0x10,
  C2 CEmmSv::sndActivationReq len=4,
  C3 errc_mob_imim_sby_set_mim_tbl len=63 (0x3F),
  C4 eval_emm_authenticate_ind_handler len=0x10,
  C5 l4c_sim_authenticate_req len=dynamic (r4).

**Expected read (Hermes soak):**
- code1 = 21 (0x15) is EXPECTED INVARIANT: the first faulting store is at dst,
  so r0-at-fault == FAR == 0x15 (r220 already proved FAR=0x15; this boot's
  code1 confirms the same fault class — if code1 ≠ 21 the fault MOVED, itself
  a decisive observation).
- code2 = faulted len names the site class:
  - 63 → C3 (ERRC MIM-table wraparound class — closed liberrc.a, LTE RRC idle
    path, matches the t~300s RF/network-init window),
  - 16 → C1/C4 (EMM classes, closed libemm.a),
  - 4 → C2,
  - other/dynamic → new caller outside the enumerated card (census U-296-3
    class) — length + code1 still bound it for the next census pass.
That read names the caller for the r223 targeted fix (with the wall-region
STOP law applied at that point).

Clobber note: the cave uses r4/r5 (r220 precedent) plus r6-r9; the stock
handler's EX frame will show these cave values — fatal path, task dies, the
print is the observable. Accepted trade, same class as r220.

## 5. Verification

verify_r222.py: **ALL PASS (16 check classes), VERIFIED** — constants re-derived
from ELF, walls re-derived from r219.payload.bin (J1/J2→I1/I2 Thumb-2 BL decode),
md5/size/hdr64/tail236 identity, 29-byte diff census confined to the declared
region, vector word + sibling pool words intact, cave disasm matching the
documented sequence (save order gated), channel bl target 0x37CA50 + tail
b.w 0x517414 asserted, whole-image outside-region identity vs r220.

## 6. Rollback / flash notes for Hermes

- Rollback anchors intact: r219b f85ff9a5 + DB 1ca5dce3; staging
  /sdcard/r220_staging.img (r220 feebb97d) remains the immediate fallback —
  r222 is payload-only, same DB, so a flash is ONE file-level swap.
- Soak expectation: type(6) repeating capture with code1/code2 = (dst, len)
  instead of (21, 2061). If NO type(6) appears at all in the onset window,
  the fault itself moved — pull dmesg + /proc/ccci_ex_info and adjudicate.
- LAWS held: zero device contact (no adb/COM/reboot), server contact ZERO this
  phase (all re-derivation local), every claim cites real tool output
  (make_r222.py + verify_r222.py + checker logs).

## 7. Deliverables (this folder)

CLAIMED_phase297.txt, r222.img, make_r222.py, verify_r222.py, REPORT.md (this
file), index.json, offline_check_phase297.py, logs/00_md5s.txt, checker
transcript (after all writes; self-cite ban held).
