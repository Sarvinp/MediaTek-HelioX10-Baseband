# REPORT - phase-340-t4b-dfsr-capture (r246 T4-B DFSR/PC capture build)

Dispatch: USER FULL-AUTO (2026-11-10 15:1x). Claim: CLAIMED_phase340_t4b.txt + STATUS
15:1x (guard-checked: zero prior phase-340-t4b claim). Laws held: ZERO device contact,
zero server/tree contact, never flash; Hermes flashes by EXACT md5 per standing law.

## 0. Situation absorbed (dispatch correction)
FLASH LOG authoritative: device record = r245 lineage (img 81c8ff83...), not the
interim stock-anchor sweep notes. With the assert ladder cleared on our lineage
(r244 Gen_Data :387 nop + r245 walk cave), the type(4) 3661119 QUC data-abort is the
campaign-goal wall itself. phase-294 T4-B2 = the ranked fix lever (phase-339 RCA).
Interim events absorbed: Hermes flashed the phase-343 r246 (:529 tolerance, bed042af)
at 15:04 -> verdict FAIL-BOOT (NEW class: MD exception type(6) Fatal-error-task,
code1=521 code2=5109977, offender SIM; ZERO :529 and ZERO :387) -> STOP rule ->
rolled back to anchors r206b + stock HTW DB. Hermes OWNERSHIP NOTICE 15:15
transferred modem-ver-246/ to THIS dispatch (newest-USER-instruction law); the
flashed phase-343 record is preserved UNTOUCHED at alt-r246-phase343-flashed/
(+ duplicate copy set alt-phase343-wrevent529/ with README-SUPERSEDED).

## 1. Re-derivation on the r245 lineage (dispatch item 1)
Base pins re-hashed EXACT: r245.img 81c8ff83..., r245.elf 1274c890...,
r245.payload c0a93083..., DB fb94cf1e... (logs/01_derive.out.txt, 02_build G1).
- VECTOR POOL @VA 0x20..0x3C verified byte-identical across payload/img/elf:
  00002A89 005173B3 005173CF 005173F7 00517415 00000000 700309F0 0010634C
  (= phase-340's CPU vector table finding: Reset-stub 0x2A88, Undef 0x5173B2,
  SWI 0x5173CE, Prefetch 0x5173F6, Data_Abort 0x517414 + seg2 ptr 0x700309F0 +
  FIQ literal 0x10634C). The DATA-ABORT VECTOR-POOL WORD = VA 0x30 = 0x00517415
  -> Data_Abort_ISR 0x517414|1 (symtab: Data_Abort_ISR 0x517415+0x1e;
  Data_Abort_Addr @0x30). LINEAGE DRIFT vs the r206 chain documented: r206b pool
  word was 0x517C9D -> r245 is 0x517415; the r206c site 0x30D78 is now owned by
  UL1D_MIPI_MetaBsiDebug+0x68 (live code) - re-derivation was mandatory and
  non-optional (NO-GO would have triggered on the stale coordinate).
- FATAL CHANNEL: kal_fatal_error_handler_int symtab @0x37CA51+0x58 (r206b era
  used 0x37D3D8 - also drifted; now inside do_send_msg+0x70 region). r206c-proven
  AP-visible channel retained by NAME, address re-derived.
- CAVE SITE: seg1 census = 328 zero runs >=44B but ZERO unowned+ref-free >=44B
  (r245 walk cave already consumed 0x73A002; 0x6D36EA is inside
  NVRAM_EF_HMU_CONFIG_DEFAULT). SEG2 route selected: the unowned zero-run
  0x7003ECD0+0x1FD0 (= 0x7003ECD0..0x70040CA0) covers BOTH the capture slot and
  the cave; run contains no symtab owner, zero literal refs, zero inbound branches
  (01_derive census + branch census). Seg2 executability is field-proven (the V1
  ring cave @0x7003ECA8 executes in every r241+ boot; R2-prime precedent site).
- CAPTURE SLOT 0x7003F100 = ring base 0x7003ECD0 + 0x430 (phase-336 layout,
  beyond the 0x40-entry ring span 0x7003ECD0..0x7003F0D0): zero-identical across
  all 3 layers, unowned, zero refs. Owner probes None for 0x7003ECA8 / 0x7003ECD0 /
  0x7003F0D0 / 0x7003F100.
- MAPPING LAWS re-derived (G-MAP): payload seg1 = VA, payload seg2 = VA-0x70000000
  +0x75071C; elf seg1 = VA+0x8000, elf seg2 = VA-0x70000000+0x768000 (p_offset
  0x768000, program-header derived); img = hdr64 + payload + tail236 identity
  (asserted globally; img seg1 = VA+64, img seg2 = payload seg2 + 64). The old
  r206-era img seg2 law (+0x768000 against the r206 img) is SUPERSEDED for this
  container family. 3-layer landmark agreement proven at ring base (zeros), cave,
  and slot.

## 2. The patch (dispatch item 2)
TWO regions per layer, 65 bytes each layer (pool 4B + cave 61B nonzero inside the
64B cave span; 3 coincident-equal benign zero bytes):
- VA 0x30 (vector pool data-abort word): 00517415 -> 7003F141 (cave|1, Thumb).
  Sibling pool words 0x20/0x24/0x28/0x2C/0x34/0x38/0x3C asserted intact.
- VA 0x7003F140: 64-byte cave (capstone round-trip, 22 instructions):
    push {r4, r5, r6, r7, lr}          ; save scratch + LR_abt
    mrc p15, 0, r4, c6, c0, 0          ; r4 = DFAR (CP15 FAR c6)
    mrc p15, 0, r5, c5, c0, 0          ; r5 = DFSR (CP15 c5)
    movw r6, #0xF100 / movt r6, #0x7003 ; r6 = 0x7003F100 capture slot
    str r5, [r6]                       ; slot[+0] = DFSR
    str r4, [r6, #4]                   ; slot[+4] = DFAR
    sub.w r0, lr, #8 ; str r0, [r6, #8] ; slot[+8] = PC (faulting insn; same
                                         lr-8 convention the stock ISR uses)
    str.w lr, [r6, #12]                ; slot[+12] = LR_abt raw (PC+8 ARM /
                                         PC+4 Thumb; SPSR.T discriminates)
    mov r0, r4 / mov r1, r5            ; fatal(code=DFAR, info=DFSR)
    movw r3, #0xCA51 / movt r3, #0x37  ; r3 = 0x37CA51 (bl is illegal seg2->seg1,
                                         +-16MB range law, phase-341 precedent)
    blx r3                             ; kal_fatal_error_handler_int -> AP prints
                                         "code 2 = <DFAR decimal>" (r206b-proven)
    pop {r4, r5, r6, r7} / ldr r6, [sp] / mov lr, r6 / add sp, #4   ; restore
                                         scratch AND LR_abt (fallback correctness)
    movw r6, #0x7414 / movt r6, #0x51 / bx r6  ; -> stock Data_Abort_ISR 0x517414
LOG-NOT-HALT PARITY: the stock ISR body, the EX-frame path, and the fatal channel
are untouched; the cave only records + calls the channel first, then enters the
stock handler. Stock Data_Abort_ISR bytes and kal_fatal_error_handler_int bytes are
in the must-not-touch census (unchanged, pre and post).
Register discipline: r4-r7+lr saved/restored; r0/r1 carry (DFAR, DFSR) and r3 is
the fatal-call scratch per AAPCS - the stock EX frame will print cave-scratched
r0/r1/r3; the CLEAN values live in the slot and in the fatal code2/info pair
(same accepted class as the r206c design).

## 3. Gates (dispatch item 3)
offline_check (logs/03_offline_check.out.txt): **40 PASS / 0 FAIL, rc=0**.
- G1: 4 base lineage pins + delivered sizes EXACT.
- G2: pool words + DA redirect 7003F141 x3; capture slot zero x3; cave sequence
  exact (22 insns, capstone).
- G3: whole-file diff confined to {0x30..0x33, 0x7003F140..+64} per layer; base
  pool word == 0x00517415 and base cave site all-zero asserted per layer.
- G4: must-not-touch x12 regions x3 layers byte-identical (r242 argcopy nop
  0x1EB2E4; r244 :387 nop 0x476D00 + :384 blx 0x476CF0; r245 walk head 0x1EB3B8 +
  walk cave 0x73A002; imm_bsi head 0x1EB8E8; V1 ring head 0x700397C0 + V1 cave
  0x7003ECA8 + ring base zeros 0x7003ECD0; stock Data_Abort_ISR 0x517414+30;
  kal_fatal_error_handler_int 0x37CA50+88; kal_assert_fail_line 0x700397AC).
- G5: base needle 15745100 unique-at-pool per layer (payload count=1 @0x30, img
  count=1 @0x70, elf count=2 with the 2nd hit @0xC933C4 adjudicated BENIGN =
  non-PT_LOAD debug region, pool@0x8030 verified; delivered cave unique; new pool
  word 41f10370 unique).
- G6: img = hdr64+payload+tail236 identity; DB byte-identical to the paired r245
  DB; PATCH-MANIFEST md5s recompute EXACT; manifest cave bytes == delivered.
- G-MAP: ring landmark zero-identical x3; cave byte-identical x3; slot zero x3.

## 4. Deliverables (modem-ver-246/)
r246.img              812d740db268521123131012e101027a
r246.payload.mdbin    dcad0f507eabb116921425d2a480f866
r246.elf              979d698b774a2363c09fa4b1bec27cc5
BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24.r246  fb94cf1e6a8802ebad848dcab016ac2a  (PAIR)
plus 00_md5s.txt (table re-verified EXACT vs files), PATCH-MANIFEST.json,
FLASH_CLEARANCE.txt (fully filled: FLASH-0644 + amended RESTART-BOOT cold reboot +
PAIR + emdlogger-disarmed + ONSET >=600s + STOP rules + rollback anchors + expected
signature + interpretation key), alt-r246-phase343-flashed/ (Hermes-preserved
flashed phase-343 record), alt-phase343-wrevent529/ (duplicate copy set,
README-SUPERSEDED), README-OWNERSHIP-343-PRESERVED.txt (Hermes-owned, untouched),
verdict_pulls/ (Hermes-owned, untouched).

## 5. Expected verdict + interpretation key (T4-B capture armed)
- Data abort ANYWHERE in the life -> slot {DFSR, DFAR, PC, lr} @VA 0x7003F100
  (PA 0xB203F100, last-abort-wins) + AP fatal line "code 2 = <DFAR decimal>"
  (large decimal, not 3661119/881/882/883 -> hex = faulting VA). DFAR names the
  exact faulting access inside the QUC engine = closes U-339-3 and arms the FINAL
  fix design (zero 3661119 = END CONDITION).
- :387/walk frames: zero expected (inherited caves). :529 frames: possible
  (armed on r245 lineage) = EXPECTED-ARMED, not a regression, does NOT void the
  capture verdict. NEW family (type(6)-class) or FAIL-BOOT = STOP -> rollback
  anchors r206b (r206b.img md5 in FLASH_CLEARANCE) + stock HTW DB.
- 3661119 persists with NO large code2 and slot still zero = the QUC fault is NOT
  a data abort (software assert/other exception class) -> next probe = same cave
  class on Undef/Prefetch ISR words (r206c interpretation key row 2), NOT byte
  iteration on this build.
- Cave broke boot (no fatal at all) = revert to anchors (r206c key row 3).

## 6. Residuals / handoff
- Slot extraction path: primary = the AP dmesg fatal line (no extraction needed);
  secondary = MD-RAM slot read PA 0xB203F100 via a future CCI-DUMP window
  extension (the banked CCI-DUMP blocks cover PA 0xB2000000..+0xFF only - the
  slot is OUTSIDE today's dumped window; /dev/mem reads stay BANNED per kit v7
  SAFE-CORE law).
- Zero device contact held by opencode for the entire phase; phone state owned by
  Hermes (currently at rollback anchors r206b + stock DB per the 15:0x rollback).

## 7. Evidence files (this folder)
logs/01_derive.out.txt (derivation census), logs/02_build.out.txt (build +
round-trip + diff census), logs/03_offline_check.out.txt (40 PASS / 0 FAIL),
logs/00_hashclaim.txt (claim-time re-hash), scripts/01_derive.py, 02_build.py,
03_offline_check.py, 04_clearance.py, 05_fixhashes.py (superseded no-op - the
04 regeneration produced clean hashes; kept for the record).
