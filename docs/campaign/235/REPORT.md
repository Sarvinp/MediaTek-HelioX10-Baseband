# phase-313-r234-restore-initializer — REPORT.md

Folder: D:/htc-modem/modem-ver-235 | Worker: opencode | Date: 2026-11-09
Claim: CLAIMED_phase313.txt (09:1x) | Checker: offline_check_phase313.py
→ logs/offline_check_phase313.out.txt (**22 PASS / 0 FAIL, rc=0**, run 09:47)
Mode: ANALYSIS-ONLY — **T1 STOP RULE FIRED: the decode contradicts draft D2's
argument assignment. NO build, NO tree edits, NO img delivered.** Options card
below names the corrected fix for Hermes adjudication.

---

## 0. T0 (MANDATORY): the phase-309 md5 discrepancy — EXPLAINED

Claim to explain: phase-309 DONE declared PRIMARY `r233.img =
fc21767807f7f89df3f60d583239398d`, but Hermes flashed and found on-device
`028578487c5c8c779699a0995a17cd46`.

**Root cause: a worker↔Hermes RACE on the same deliverable path. Hermes gated
and flashed the phase-309 v2 LCSH clean-rebuild artifact set while the phase-309
worker was still mid-phase; the worker then OVERWROTE modem-ver-234/r233.img
with the corrected PRIMARY (fc217678) ~40 min later and declared it — after the
flash had already happened. fc217678 never left the folder; it REPLACED the
flashed artifact in the folder, which is why the folder and the device disagree.**

Timeline, every step citing real artifacts on disk (all mtimes local file system,
hashed by me this phase — checker T0.2/T0.3/T0.4/T0.5/T0.6/T0.7 PASS):

| When (2026-11-09) | Event | Evidence |
|---|---|---|
| 07:3x | phase-309 claimed; edit applied (.orig-309-gated) | CLAIMED_phase309.txt mtime 07:32; modem-ver-234/scripts/apply_edit_309.py 07:35 |
| 07:40 | v1 build ran (HIAU flavor — flavor discovery) | logs/02_build_r233.out.txt mtime 07:40:24 |
| 07:46–07:50 | v2: make.ini→LCSH, `make.sh c`+`new`, donor-envelope pack | logs/03_build_r233_v2.out.txt mtime 07:50:32; the log itself records: payload b16ee382… 9000944B, **img md5 028578487c5c8c779699a0995a17cd46 9001244B → /tmp/r233.img**, ELF fc3698dc…, **DB a1e29e847a7003400b953a6eb586ced8** (checker T0.5/T0.6/T0.7) |
| ~07:50 | v2 set fetched into modem-ver-234/ → **r233.img = 02857848 sat in the folder** | fetch script scripts/build_r233.sh 07:47 mtime; folder state at this moment is what Hermes then saw |
| 07:5x (3rd) | **Hermes sweep re-hashed EXACTLY the v2 set: img 02857848 + DB a1e29e84 → GATES ALL GREEN → FLASH IN PROGRESS** (STATUS 07:5x(3rd)) | Hermes's own STATUS line: "Hermes-own re-hash EXACT: img 02857848…, DB a1e29e84…" — the static gates it re-checks (custom_configmem real body, 740-join veneer) are flavor-invariant, so the LCSH v2 ELF fc3698dc passed them too |
| ~08:0x | **r233 = 02857848 + DB a1e29e84 FLASHED to the device** | Hermes 07:5x(3rd) "FLASH IN PROGRESS"; later confirmed on-device 02857848 (cron sweep 08:4x) |
| 08:02–08:07 | r233.elf.id0/.id1 IDA databases created from the v2 LCSH ELF fc3698dc (sibling session) | modem-ver-234/r233.elf.id0 mtime 08:07:51 (checker T0.7) |
| 08:05–08:20 | phase-309 worker diff probes → **v2 LCSH FAILED the mandated diff gate (~11k fn drift)** → flavor discovery → decision: PRIMARY = r228 base + 4B NOP | logs/probe_diff.out.txt 08:05, probe_classify.out.txt 08:16, probe_files.out.txt 08:23; REPORT.md §2 |
| **08:44:54** | **worker OVERWROTE modem-ver-234/r233.img with the corrected PRIMARY: fc217678 (r228 06997396 + 4B NOP, 9001272B)** | scripts/t3_build_r233.py run 08:44:49; logs/t3_build_r233.out.txt 08:44:54 records "r233.img written md5 fc21767807f7f89df3f60d583239398d"; **current disk hash re-verified by me NOW = fc217678 (checker T0.2), mtime 08:44:54** |
| 08:45–08:48 | verify 15/15 + determinism twin (logs/t3_rebuild_check.img = fc217678, checker T0.3) + 00_md5s.txt 08:46:35 + REPORT.md 08:48:47 declared PRIMARY | logs/verify_r233.out.txt; logs/00_md5s.txt line 3 |
| 08:5x | worker STATUS line: "PRIMARY DELIVERABLE r233.img fc217678 … READY FOR HERMES VERIFICATION + AUTO-FLASH" — **written after the device was already on 02857848** | STATUS 08:5x entry |
| 09:0x | Hermes VERDICT: "phase-309 … VERIFICATION FAIL vs declared md5: ON-DEVICE img is the … rebuild, NOT the 08:5x-declared deliverable" | STATUS 09:0x entry |

Two consequences, both now stated explicitly:

1. **What is on the phone is NOT the phase-309 intended fix.** The device stack
   since ~08:0x = **v2 LCSH clean rebuild img (02857848) — a bare fresh rebuild
   with the wall-composite + r228 stability patches ABSENT** — plus, since
   Hermes's 09:05 OPT-A swap, **DB 1ca5dce3 (HIAU-lineage anchor)**. The
   declared PRIMARY (r228+4B-NOP, fc217678) never reached the device.
2. **This materially re-frames the phase-312/313 context**: the "r233 platform"
   that boots stable (md_s=1, zero 740, zero 3661119, 1794s+) is the LCSH-fresh
   build, NOT the r228-equivalent+NOP. Empirically the current tree boots
   wall-quiet WITHOUT the composite patches on this platform (fresh LCSH
   evidence). phase-312's OPT-A verdict (DB re-pair = NO CHANGE) therefore holds
   on the LCSH img, and T1a (starved initializer) remains the confirmed sole
   blocker — unchanged for the fix design.

phase-309 stays NOT-DONE per Hermes; this section is the required explanation.
No artifact was deleted or rewritten to make this story: both candidate imgs
are still on disk and hashed (02857848's identity is proven by its build log +
Hermes's own re-hash lines; fc217678 is on disk now).

## 1. T1: draft D2 verification — **VERDICT: D2 CONTRADICTED (binding STOP RULE)**

All evidence from local r219.elf md5 27e6aa3a3618f75cf66c61eebd9a0e8e (checker
T1.1), fresh capstone+pyelftools runs banked in logs/ (t1_d2_verify.out.txt,
t1_d2_verify_supplement.out.txt, t1_magic_probe.out.txt, t1_al_reset_store.out.txt).

### 1.1 The binary contract of sim_get_ps_info @0x4E3911 (0x534B)

```
004e3910  push.w {r4,r5,r6,r7,r8,sb,sl,fp,lr}
004e391a  mov   r4, r1          ; r4 = ARG B
004e391c  str   r0, [sp,#0x1c]  ; arg A parked on stack
...
004e39d0  ldrb.w r1, [r4, #0x480]   ; ctx-class derefs are on r4 = ARG B
004e39fe  add.w  r0, r4, #0x490     ; the "fake-IMSI" memcpy source = ARG B + 0x490
004e3a04  blx    0x3fac30           ; (memcpy 9 bytes)
004e3a14  mov    r1, r4             ; ARG B passed as ctx to the whole sim_read batch
```

- **The context-carrying argument is ARG B (r1)** — every ctx-field deref in the
  body (+0x480 reads, the +0x490 IMSI copy, and `mov r1, r4` into the
  sim_read_cnl/dck/… batch and the inline sim_task_main dispatches) uses r4,
  and the prologue binds r4 = r1 (checker T1.4/T1.5).
- **Arg A (r0)** is a small byte-ish value: the legit caller loads it from a
  local status byte, and the body stores it as a byte (`strb.w r2, [sb, #7]`
  @0x4E3E02) and passes it to 0x4E32A8 (@0x4E3DEE, checker T1.7 decode chain).

### 1.2 The legit closed-lib caller sets the contract (sim_initialization @0x4E3E45)

```
004e3e8e  ldrb.w r0, [sp, #7]   ; status byte  (ARG A)
004e3e92  mov    r1, r4         ; sim-task context  (ARG B)
004e3e94  bl     0x4e3910       ; sim_get_ps_info
```
sim_initialization's own r4 is the sim context (its body uses [r4,#0xf],
[r4,#0x56e], [r4,#0x6f1]) and it is passed r4 = r0 by ITS caller — the sim-task
context object, same field-offset class as sim_context_g (checker T1.6/T1.7).

### 1.3 sim_context_g IS the right real context — draft's VALUE is right, SLOT is wrong

symtab: `sim_context_g @0xF37684A0, size 0x14E0, STT_OBJECT` (checker T1.2).
Every observed ctx field offset in this subsystem (0x6, 0xD, 0xF, 0x14, 0x480,
0x484, 0x490, 0x569, 0x56E, 0x578, 0x6F1, 0xA64) is < 0x14E0 — consistent
object. So D2's intent (feed the REAL context) is correct; **D2's CALL SHAPE is
wrong**.

### 1.4 THE CONTRADICTION

Draft D2 (phase-310 ROOT-CAUSE-ANALYSIS.md s6) reads:
`sim_get_ps_info((kal_uint32)sim_context_g, 0);`
→ r0 = 0xF37684A0 ("arg A slot"), **r1 = 0 ("arg B = context slot = NULL")**.
Under the decoded contract this re-creates the poison class exactly:
ctx slot NULL → the body's [r4,#0x480]/[r4,#0x490] derefs hit low addresses and
sim_al_reset's handle store (§1.6) writes to NULL+0x484 — the same failure
mechanism as the r228 garbage-ctx lineages, only with a deterministic 0. It
would restore boot progress (the initializer runs) but leave sim_hd poisoned ⇒
740 asserts return. Additionally arg A would receive 0xF37684A0 where the body
stores a byte — wrong semantics.

Per the INBOX's binding rule — "decode contradicts D2 ⇒ STOP, analysis-only +
options card, NO build" — **T2 was not executed.** No tree edit, no make.ini
touch, no build, server untouched this phase.

### 1.5 The lineage call site explains the r228 poison exactly (bonus RCA)

r219/r228 hook (htc_imsi_try_fill @0x6A7495, checker T1.8/T1.9):
```
006a7498  ldrb   r4, [r3]          ; global status byte
006a749c  cmp    r4, #0 / bne exit ; hook runs ONLY when byte == 0  ⇒ r4 == 0
006a74e6  mov    r0, r4            ; ARG A = 0  (proven-zero)
006a74e8  bl     0x4e3910          ; ARG B (r1) = WHATEVER construct_int_peer_buff
                                   ; left in r1 — UNINITIALIZED GARBAGE
```
The lineage binaries' poison was **arg B = garbage register leftover** (not the
"(0,0)" of the tree source, and not a deliberate pointer): garbage ctx →
sim_al_reset's handle store landed in garbage+0x484, real sim_context_g+0x484
never initialized → later Sim_Cmd_All reads the stale slot → guard fails →
dcl_sim.c:740. This upgrades phase-309's model with exact register mechanics.

### 1.6 Residual 740-poison paths a restored call could open (the INBOX T1 ask)

Complete guard chain, all decode-verified (checker T1.10–T1.15):

1. **Handle producers → ctx+0x484**: `sim_al_reset @0x4F4760`:
   `movw r0,#0x1401; mov r1,r5(=0); bl DclSIM_Initialize(=DclSIM_Open @0x109DC9);
   str.w r0, [r4,#0x484]` (checker T1.12) — gated by `[r4,#0xA64]==0` (once),
   with its own assert (line 0x968=2408) if Open returns 0/-1. 9 direct callers
   (sim_reset_req_handler, sim_start_req_handler, sim_read_imsi_req_handler,
   sim_connect_with_phone, sim_plug_in_ind_handler, sim_recovery_timer_expiration,
   sat_procomm_refresh, sat_reissue_refresh_handler, usim_recovery_as_sim).
2. **Handle consumers**: 6 wrappers call DclSIM_Control @0x109EFC —
   sim_driver_reset_api / cmd_api / get_card_info_api / set_clk_stop_mode_api /
   get_speed_api / query_9000OnSelect_api; each loads the handle from
   **[ctx+0x484]** (checker T1.13 shows cmd_api: `ldr.w r0,[r3,#0x484]; bl`).
   Sole BL caller of sim_driver_cmd_api = **Sim_Cmd_All** (@0x4F2166).
3. **The guard**: `[hdl]==0x5A5A5A5A && [hdl+0x18]==0xA5A5A5A6` @0x109F1C-2A,
   fail → `mov.w r2,#0x2E4` (=740) + blx 0x3FB458 @0x109F34 (checker T1.10/11).
4. **Magic census**: 0xA5A5A5A6 = ZERO occurrences image-wide; 0x5A5A5A5A = 7
   occurrences, all inside instruction/text streams, ZERO in data tables
   (checker T1.14/15) ⇒ the handle-table magic is runtime-stamped by the closed
   DCL layer (the 5-slot, 0x1C-stride table @0xF295B86C seen in DclSIM_Open).
5. **Open D3 draft bug found**: `DclSIM_Open(0, 0)` (D3 as drafted) hits the
   arg-check `cmp r0,#0x1401 → error path → return -1` — the drafted repair
   would store **-1** as the handle. Any D3' must call **DclSIM_Open(0x1401, 0)**
   (exactly what sim_al_reset does @0x4F4756).

**Key predictive consequence**: under the corrected call (real ctx in ARG B),
sim_al_reset's store lands the REAL runtime DCL handle in the REAL
sim_context_g+0x484 → the guard receives a genuine handle → **740 expected NOT
to return** (stock-parity flow). phase-310 EXP-2's pessimism ("magic never
initialized by this path") is resolved by §1.6-1: the handle IS produced by
DclSIM_Open inside sim_al_reset, not by the thunk.

## 2. T2: NOT EXECUTED (STOP RULE)

- Server: zero reads/writes this phase (no ssh commands issued).
- Tree: custom_imsi_thunk.c untouched (still phase-309 live state 0dd7b85b);
  make.ini untouched; no .orig-313 created (nothing modified).
- No build, no img, no DB produced. modem-ver-235/ contains analysis artifacts
  only (this REPORT, checker, scripts/, logs/, CLAIM).

## 3. OPTIONS CARD (ranked; Hermes adjudicates the next build)

**OPT-1 (RECOMMENDED) — r234 = corrected D2′, full HIAU clean rebuild** (the
phase-313 T2 pipeline unchanged except the call):
```c
{
    extern void sim_get_ps_info(kal_uint32 a, kal_uint32 b);
    extern kal_uint8 sim_context_g[];   /* 0xF37684A0, size 0x14E0 */
    sim_get_ps_info(0, (kal_uint32)sim_context_g);   /* ctx = ARG B */
}
```
- ARG A = 0: exactly what the boot-proven lineage passes (hook gate proves
  r0==0 at the call, §1.5) and the body stores it as a byte — proven harmless.
- ARG B = real context: matches the legit caller class (§1.2) and the ctx-object
  size (§1.3).
- Pipeline per the INBOX T2 design: .orig-313 backups (thunk + make.ini
  as-found), HIAU-shell flavor, FULL clean rebuild, donor-envelope pack, HIAU
  BPLGU DB pairing, ELF-diff gate vs r219.elf (expect: thunk delta + documented
  generated-content churn classes per phase-309 REPORT §2.4 — the gate must be
  run as a classifier, not naive byte-equality), restored-call bytes == this
  call shape.
- **Expected soak signature**: initializer runs on the REAL context → SIM file
  batch + inline sim_task_main dispatch advance the REAL state machine → SIM
  task serves ICC reads → RILD init completes → gsm.version.baseband populates
  → gsm.sim.state READY (if upstream walls stay quiet — LCSH-fresh evidence
  says they may); zero 3661119; **740 expected NOT to return** (§1.6 prediction).
- Failure classes and what each would prove:
  - 740 asserts return → the DCL-table magic is stamped LATER than the thunk
    tick-60 window (timing class) → OPT-2 (D3′).
  - Silent early-stop returns (md_s frozen) → initializer under real ctx has a
    second dependency (e.g. pre-CCCI NVRAM) → escalate with IDA on r234.elf.
  - 3661119 returns → fresh-rebuild wall class IS live on HIAU → composite
    re-derivation phase (phase-309 §4 promotion path).

**OPT-2 — D2′ + D3′ handle repair (single build)**: append
`*(volatile void **)((kal_uint8*)sim_context_g + 0x484) = DclSIM_Open(0x1401, 0);`
after the initializer call. Note the draft fix: Open REQUIRES arg0==0x1401
(§1.6-5). Two variables in one build — only if OPT-1's soak shows 740 return;
also note sim_al_reset rewrites the slot on its own events, so D3′ is a
patch-up, not the durable fix, if the timing class is real.

**OPT-3 — minimal-risk binary variant on the proven r228 base**: 12–16B in-place
patch at hook 0x6A74E6: replace `mov r0, r4; bl` with
`movw r1,#0x84A0; movt r1,#0xF376; movs r0,#0; bl 0x4E3910`
(loads real ctx into the CORRECT arg slot, keeps ARG A=0) — single-variable vs
the boot-proven r228 walls-and-all baseline (modem-ver-229/r228.img 06997396
local-verified). Lower build risk (no fresh-rebuild nondeterminism), but leaves
the tree/source out of sync and re-introduces the r228 WDT-era base. Hermes's
call between OPT-1 (source-clean) and OPT-3 (minimal-delta).

## 4. Rollback / device state (zero device contact held)

- Device stack right now (per Hermes STATUS, untouched by me): img 02857848
  (LCSH v2 rebuild) + DB 1ca5dce3 (OPT-A re-pair, 09:05); previous DB backed up
  a1e29e84 on /sdcard + modem-ver-234/.
- Rollback anchors LOCAL+VERIFIED: r228.img 06997396 (modem-ver-229/, re-hashed
  this phase, checker T0.4) + r219.bplgu 1ca5dce3 (modem-ver-219/); r226
  de22ce71 /sdcard. One-swap rollback ready.
- In-folder: phase-309 PRIMARY fc217678 (r228+4B-NOP) still on disk + verified
  (checker T0.2/T0.3) — a valid no-poison/no-progress candidate if ever needed.

## 5. Laws held

- ZERO device contact (no adb, no serial, no COM) — phone Hermes-owned.
- NO flash by opencode. Server untouched (no ssh this phase — nothing to do
  under the STOP RULE).
- Every claim cites real tool output: scripts/ (4 decode scripts) + logs/
  (4 decode transcripts) + offline_check_phase313.py → logs/offline_check_phase313.out.txt
  (**22 PASS / 0 FAIL, rc=0**, run 09:47 — cited after ALL writes).
- INBOX re-checked before closure: no newer instruction than the 09:1x dispatch.
