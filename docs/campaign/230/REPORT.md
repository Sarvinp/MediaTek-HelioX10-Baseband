# phase-305-r229-dcl-sim-assert-rca — REPORT.md

Folder: D:/htc-modem/modem-ver-230/ (claimed via CLAIMED_phase305.txt)
Executor: opencode. Date: 2026-11-08 (INBOX top dispatch 2026-11-08 23:5x).
Phase type: ANALYSIS-ONLY RCA + OPTIONS CARD (no build delivered — valid DONE per
dispatch: "analysis-only DONE is a valid outcome (phase-296 precedent)").
Device state (UNTOUCHED, zero device contact this phase): r228.img
06997396b24e8e1f487491132718d51e + paired DB 1ca5dce3 ON DEVICE.
Server: READ-ONLY (grep/sed/nl/nm/cat only; self-cleaning nothing-to-clean: no
/tmp scratch files persisted, no tree writes, no builds).

---

## 0. EXECUTIVE VERDICT

- **T1**: The linked DclSIM_Control variant is **driver/devdrv/usim/src/dcl_sim.c**
  (pinned three independent ways, sec. 2). The dcl_sim.c:740 assert is the
  resource-record guard check
  `if(SIM_RESOURCE_HEAD != resource->guardHead || SIM_RESOURCE_TAIL != resource->guardTail) ASSERT(0);`
  (guard-if @ source line 739, **ASSERT(0) @ line 740** — exactly the dmesg
  `line = 740`). The complete caller chain is named (sec. 3).
- **T2**: verdict **(a) — CAUSED by the r228 2563 graceful return**, proven at
  two independent levels (sec. 4): the REACH level (soak evidence: no pre-r228
  build ever executed the asserting Control stage alive) and the MECHANISM level
  (disasm: the 2563 return lets the NULL-ctx body of sim_get_ps_info execute,
  whose NULL+K derefs land SILENTLY in the mapped low image and propagate bogus
  ctx/IMSI/slot data into the SIM task). Reading (b) — "independent upstream
  defect previously masked by the r226 WDT loop" — is **REFUTED as the primary
  cause**: the asserting stage never ran alive on any pre-r228 build, and the
  bogus-handle state is itself a product of the newly-live NULL-ctx cascade.
- **T3**: Option A (targeted byte-level fix) is **NOT available** — no concrete
  byte-level ROOT fix is nameable yet (a queryspeed-skip patch would suppress the
  assert but leave the corruption cascade live). **Option B (capture) is RANK 1**;
  Option C (keep-r228) is the fallback. Analysis-only DONE delivered; no build.

---

## 1. LIVE SIGNATURE (raw soak evidence, agent-bridge/soak-r228/d1..d5.txt)

All five d1..d5 pulls carry the full signature (offline checker `soak.r228.5files.*`):
```
exception type(5):ASSERT
filename = dcl_sim.c
line = 740
para0 = 0, para1 = 0, para2 = 0
ELM_status: de
... reset MD after WDT 0 ...
```
- First event d1 at kernel t=127.579s; WDT reset pairs ~11.5s apart
  (127.6/139.1, 196.0/207.5, 264.3/275.6, 333.1/344.6, 628.8/640.2) — a pair per
  pull: each MD life asserts once (~10-11s into re-lives), resets, repeats.
- **Negative discriminator observed**: the NULL-handle path of DclSIM_Control
  (dcl_sim.c:731-736) prints `"Invalid 'handle' param in DclSIM_Control\n\r"`
  via DRV_ICC_print_str before returning -6 — **that print is ABSENT** from all
  soak pulls (checker `soak.r228.no.invalid.handle.print`) → the handle at the
  assert was NON-NULL (the guard check ran).
- para0/1/2 = 0/0/0 consistent with the bare `ASSERT(0)` (no extra args).

---

## 2. T1 — VARIANT PIN (three independent evidence classes)

**(1) ELF assert-filename string (r219.elf 27e6aa3a…):**
The three assert blocks in DclSIM_Control load r1 from a literal before
`blx __kal_assert_fail_line_veneer 0x3FB458`:
- pool VA 0x109F7C = 0x006CD1D5, pool VA 0x109F80 = **0x006D4E5E**
- string @VA 0x6D4E5E = **`"driver/devdrv/usim/src/dcl_sim.c"`** (the compiled
  `__FILE__`-class literal of the asserting translation unit).

**(2) Compiled line constants match the devdrv/usim source exactly:**
| ELF mov.w r2,#imm | site | tree line (devdrv/usim/src/dcl_sim.c) |
|---|---|---|
| 0x2E4 = 740 @0x109F2E | guard-fail assert | **740 `ASSERT(0);`** (guard-if @739) |
| 0x2E8 = 744 @0x109F40 | driverHandle==UDEF assert | **744** (if @743) |
| 0x2F0 = 752 @0x109F60 | invalid-cmd assert | **752** (else @751) |

Server transcripts (logs/t1_server_line_slices.txt, absolute `nl` numbers):
```
738  resource = (DCL_SIM_RESOURCE *)handle;
739  if(SIM_RESOURCE_HEAD != resource->guardHead || SIM_RESOURCE_TAIL != resource->guardTail)
740      ASSERT(0);
...
743  if (SIM_RSC_HANDLE_UDEF == resource->driverHandle)
744      ASSERT(0);
...
752      ASSERT(0);
```
Exclusions: storage/sim/src/dcl_sim.c line 740 = `prRst = &(data->rSIMRst);`
(NOT an assert — matches Hermes's note); drv/src variant not linked (dep/nm
evidence below). NOTE: the INBOX's "neighboring asserts @747/@755" are off by 3
lines vs the actual tree; the compiled ELF constants (744/752) are authoritative.

**(3) Build/link evidence (LCSH6795_LWT_L/LWG build config):**
- `make/module/driver/devdrv/usim.mak` SRC_LIST line 1:
  `driver/devdrv/usim/src/dcl_sim.c` (logs/t1_server_usim_mak.txt).
- `build/LCSH6795_LWT_L/LWG/bin/dep/devdrv.dep` line 345:
  `dcl_sim.obj: driver/devdrv/usim/src/dcl_sim.c` (logs/t1_server_usim_mak.txt).
- `arm-none-eabi-nm build/LCSH6795_LWT_L/LWG/bin/lib/libdevdrv.a`:
  `dcl_sim.obj` exports `DclSIM_Control` + the 11 `DCL_SIM_CTRL_API_*` handlers
  — the exact set the ELF dispatches through `DclSIM_APITbl` @0xF277CEC0.

**Constants:** `SIM_RESOURCE_HEAD 0x5a5a5a5a` (:220), `SIM_RESOURCE_TAIL
0xa5a5a5a5` (:221), `SIM_RSC_HANDLE_UDEF 0xffffffff` (:223) — exactly the ELF
guard compares (`b3f15a3f` = cmp.w r3,#0x5A5A5A5A @0x109F1E, `b3f1a53f` =
cmp.w r3,#0xA5A5A5A5 @0x109F26).

---

## 3. T1 — ASSERT-CHAIN DECODE (all from r219.elf; r228 differs from r219b only
   in the declared wrapper/cave/wall regions — all DCL/SIM code regions identical)

### 3.1 DclSIM_Control @0x109EFC|1 (sz 0x8C)
```
cbnz r0 → non-null required (NULL → "Invalid 'handle' param" print + return -6)
[r0+0x00] == 0x5A5A5A5A (guardHead)  else → ASSERT(0) line 740   ← OBSERVED EVENT
[r0+0x18] == 0xA5A5A5A5 (guardTail)  ↗
[r4+0x14]++ overflow → ASSERT line 744
cmd <= 10 → blx DclSIM_APITbl[cmd] (pool 0x109F84 = 0xF277CEC0)
cmd  > 10 → ASSERT line 752 + return -2
```
### 3.2 Resource pool (DclSIM_Initialize @0x109D60, sole caller Drv_Init_Phase2
     @0x104D6E; calls sim_init_all_cb @0x109DA8 — sanity: exactly 1 caller ✓)
- `simResource[5]` static BSS @**0xF295B86C** (sz 0x8C; 0x1C/rec). Guards +
  UDEF written per record (:365-367). Neighbors: pmu_parameter_size @0xF295B86A,
  **fgSIMInit @0xF295B8F8**, **dclSimArb (sem) @0xF295B8FC**, usim_cb @0xF295B900.
- SOURCE ANOMALY (noted, not the 740 mechanism): `fgSIMInit = KAL_FALSE` is
  never set TRUE inside the init branch (:359-360 class) → every
  DclSIM_Initialize call re-zeroes and re-fills the records (guards end intact).
### 3.3 DclSIM_Open @0x109DC8
- `dev != DCL_SIM` → print + return DCL_HANDLE_INVALID (-1); DCL_SIM = 0x1401
  (dcl.h:532-533 — matches sim_al_reset's `movw r0,#0x1401` @0x4F4756).
- Scans 5 records for `assigned==0`; stores thdId + allocatedPoint(=LR) and
  returns `&simResource[i]` (:451); exhausted → `DCL_HANDLE_NONE` (0) (:455).
- **Sole ELF caller: sim_al_reset @0x4F475C** (closed libsim — source file
  string "modem/sim/src/sim_driver_interfaces.c"; header in-tree:
  modem/sim/include/sim_driver_interfaces.h declares the seven wrappers).
- sim_al_reset stores the Open result into **ctx->sim_hd (+0x484)**
  (sim_private_struct.h:613) **UNCONDITIONALLY** (@0x4F4760), checks
  `adds/cmp/bhi` only to PRINT a failure (line 2404) and continues; the
  open-gate flag is **is_sim_hd_valid (+0xA64)** (:686; set @0x4F4822, cleared
  by sim_start_req_handler @0x4E4870, initialized 1 by sim_init @0x4E6462).
- sim_hd writers image-wide (ldr.w/str.w #0x484 census, 15 sites): sim_init
  (zero @0x4E6420), sim_al_reset (Open result @0x4F4760), the six wrappers
  (load). No other writer.
### 3.4 DclSIM_Control callers (ELF, EXACTLY 6 — all closed-libsim wrappers)
| wrapper (sim_driver_interfaces.c) | cmd | call site | upstream |
|---|---|---|---|
| sim_driver_reset_api 0x4F1C40 | 0 | 0x4F1C76 | sim_reset_with_phone, sim_disconnect_with_phone, sim_al_recovery, usim_al_recovery, sim_al_reset @0x4F4864 |
| sim_driver_cmd_api 0x4F1C88 | 1 | 0x4F1C9E | Sim_Cmd_All @0x4F2166 (29 AL handlers) |
| sim_driver_get_card_info_api 0x4F1CA6 | 3 | 0x4F1CB8 | sim_send_bt_sim_connect_cnf, sim_reset_with_phone, sim_get_atr, sat_sms_dl_req_handler, usim_al_recovery, sim_al_reset @0x4F48B6 |
| sim_driver_set_clk_stop_mode_api 0x4F1CC0 | 6 | 0x4F1CD2 | sim_set_ClockStopMode, usim_al_recovery, sim_al_reset @0x4F4C0C |
| sim_driver_get_speed_api 0x4F1D24 | 8 | 0x4F1D36 | sim_al_queryspeed @0x4F1D48 ← **sim_initialization @0x4E3F5A** |
| sim_driver_query_9000OnSelect_api 0x4F1DAC | 9 | 0x4F1DBE | usim_al_select @0x4F1DD0 |

cmd values uniquely identify the wrapper at runtime (T3-B capture key).

---

## 4. T2 — CAUSALITY GATE: VERDICT (a) CAUSED BY THE 2563 RETURN

### 4.1 REACH level (soak evidence)
- Pre-r228 builds NEVER show this assert: pulls-218/dmesg_r218_t1.log +
  dmesg_r219b_t1.log contain ZERO "dcl_sim" and ZERO type(5) lines (checker
  `prer228.*`), and soak-r226/d1-d4 only carry the type(6)/code2=5126579
  capture class (checker `r226.type6.code2.5126579`).
- The pre-r228 killer is the hook's NULL-arg call:
  htc_imsi_try_fill (0x6A7495) → bl sim_get_ps_info(0,0) @0x6A74E8 → arg1=0 →
  sim_read_service_table(NULL) → W3-guard/Memset(0x15) abort — first fire at
  kernel t=33.3s (soak-r226/d1). The pulls-218 captures are late-attached
  (first captured line t≈297.6s), so their t≈306-318s type(4) pairs are
  MID-CYCLE frames of an already-cycling MD — each MD life died at the same
  early stage and never reached the DCL-SIM Control stage ALIVE.
- r228's silent graceful return removes that death → the MD survives past the
  hook stage → the SIM-init flow that calls DclSIM_Control executes for the
  FIRST time ever → asserts at t=127.6s.

### 4.2 MECHANISM level (disasm, byte-cited — checker `gps.*`)
`sim_get_ps_info` (0x4E3910, closed sim_handler.c): **this_sim = arg1**
(`mov r4,r1` @0x4E391A). After the W3 wrapper returns 2563 on the NULL path,
the body CONTINUES — and dereferences NULL+K throughout:
- `add.w r0,r4,#0x490` @0x4E39FE + `movs r2,#9` + `blx 0x3FAC30` @0x4E3A04 =
  **memcpy(sl+5, VA 0x490, 9)** — reads 9 bytes of IMAGE as fake IMSI;
- `ldrb.w r1,[r4,#0x480]` @0x4E3A08 — reads VA 0x480 as a "slot id";
- five `0x4DF948` message posts with `mov r3,r4` (NULL ctx) @0x4E3A8E/
  0x4E3D42/0x4E3D50/0x4E3D5E/0x4E3D92 — NULL-ctx messages into the SIM task.
**VA 0x00000000..0x7506F8 is a MAPPED PT_LOAD** (filesz 0x7506F8 @file 0x8000)
→ none of these fault; they silently read/write IMAGE BYTES:
- word @VA 0x484 = **0xF1B24270** (code bytes — non-zero, not a simResource
  record), word @VA 0x490 = 0x68212C04 (checker `lowVA.*`).
A bogus ctx/slot/IMSI propagated this way reaches sim_al_reset / a wrapper,
whose `[ctx+0x484]` load yields a NON-NULL bogus handle → DclSIM_Control
guard check reads mapped-but-wrong memory → **ASSERT(0) dcl_sim.c:740**.
This mechanism uniquely matches ALL FOUR observed properties:
(i) line=740 (guards, not UDEF/744, not invalid-cmd/752);
(ii) NO "Invalid 'handle'" print (handle non-NULL — excludes the 0/-1 opens);
(iii) NO data-abort/type(4) frame (handle points into MAPPED memory);
(iv) para0/1/2=0 (bare ASSERT(0)).
The alternative sub-cases are excluded by construction: handle==0 → -6 return
+ print; handle==-1 → read at 0xFFFFFFFF = abort; freshly-opened record →
guards valid (no assert); UDEF → line 744.

### 4.3 Adjudication
- (a) CAUSED: PROVEN — the asserting stage's first-ever live execution is the
  direct product of the r228 fix (REACH), and the bogus-handle state is
  generated by the newly-live NULL-ctx cascade (MECHANISM).
- (b) independent-upstream-defect-masked-by-r226: REFUTED as primary — zero
  pre-r228 evidence of this assert, and the corrupting state itself originates
  in the r228-enabled cascade.
- HONEST LIMIT: WHICH wrapper/handler first carries the bogus handle
  (get_speed via sim_initialization's queryspeed vs reset_api/cmd_api via a
  NULL-ctx message handler) is statically undecidable — the closed libsim
  dispatches dynamically (zero static BL callers/pointer literals for the
  wrappers; census logs t1_caller_census*.txt/t1_unaligned_census.txt). The
  runtime datum is one flash away (T3-B). The sim_initialization→queryspeed
  chain is statically the only NEWLY-REACHED Control path and is the primary
  suspect; the capture decides.

---

## 5. T3 — OPTIONS CARD (ranked)

### OPTION B (RANK 1) — capture the bogus-handle datum at the guard-fail site
- **Patch class**: redirect the guard-fail join in DclSIM_Control — the
  guard-mismatch branch target **0x109F2C** (currently: `ldr r0/str`; `mov.w
  r2,#740`; `ldr r1`; `blx __kal_assert_fail_line_veneer`) — to a dead-cave
  stub that first reports via the r226-PROVEN printable channel
  (`kal_fatal_error_handler_int 0x37CA50`, class-21: kernel prints code1/code2
  verbatim — r220/r226 calibration), then jumps BACK to 0x109F2C so the
  original assert still fires (behavior preserved, WDT cycle continues, datum
  re-prints every cycle).
- **Datum layout**: code1 = r4 = **handle** (the bogus pointer), code2 = r5 =
  **cmd** (uniquely names the wrapper: 0=reset_api, 1=cmd_api, 3=get_card_info,
  6=set_clk_stop, 8=get_speed, 9=query_9000). r4/r5 are already holding
  handle/cmd at 0x109F2C (entry `mov r4,r0 / mov r5,r1`) — zero register
  reconstruction needed. Est. stub ~24-32B (`mov r0,r4 / mov r1,r5 / mov r2,lr
  / bl 0x37CA50 / b.w 0x109F2C` class).
- **Cave placement law**: the phase-301-dead window [VA 0x30C40,0x30C64) is
  consumed by the r224 W2 wrapper + r228 W3 (28B) with only ~8B slack — a
  FRESH whole-image deadness census on the r228 base (r220/r222 practice:
  zero incoming edges + zero literal words) is REQUIRED for a new cave; if no
  region clears the law → STOP + fallback to C, never improvise.
- **Expected reads** (document for Hermes): code2=8 → the
  sim_initialization→sim_al_queryspeed→get_speed chain confirmed live;
  code1 small (≤0xA70-class VA) → direct NULL+K sub-path (the wrapper loaded
  [NULL+0x484]); code1 = BSS-pointer → ctx/record corruption sub-path;
  code1 = 0xF295B8xx → simResource record corrupted after a real open.
  The read names the next byte-level fix.
- ONE delta class on r228 base 06997396; verify_r229.py at the 19-check law;
  folder modem-ver-230; img r229.img.

### OPTION A — NOT OFFERED AS A BUILD (no qualifying byte-level fix yet)
The locally-patchable symptom: sim_initialization's 2563-branch falls through
to queryspeed @0x4E3F58 unconditionally (beq @0x4E3EA4 / b @0x4E3EAE both land
there). Re-targeting those 2-4B to the pop @0x4E3F5E would suppress THIS
assert — but leaves the NULL-ctx cascade (fake-IMSI memcpy @0x4E3A04 + five
NULL posts) fully live; the same corruption class would surface at the next
wall. The dispatch law requires a concrete byte-level fix naming the ROOT
cause; T2 does not produce one yet. Re-offer A only after the B capture names
the first corrupter.

### OPTION C — fallback / holding state
Keep r228: Android stable, ZERO 3661119, the r226 capture cycle remains
eliminated (Hermes-verified). Cost: MD WDT-cycles (~300s pairs), SIM NOT_READY,
baseband EMPTY. Valid if the B cave census fails or Hermes prefers to bank the
RCA first.

**Recommendation: B** (one flash, decisive datum, proven channel), adjudicate
the next fix on its capture. This phase CLOSES analysis-only.

---

## 6. DELIVERABLES + LAW COMPLIANCE
- offline_check_phase305.py — **58/58 PASS, rc=0**, one-shot transcript
  logs/offline_check_phase305.out.txt; CHECKER-LAW honored: re-executes
  pyelftools/capstone decodes + raw soak/dmesg greps + saved raw server
  transcripts; zero self-citation of this REPORT or STATUS.
- Zero device contact (no adb/COM/reboots). Phone stays r228 06997396 + DB
  1ca5dce3.
- Server READ-ONLY: find/grep/sed/nl/nm/cat only; no tree writes; no builds.
- Logs: logs/00_md5s.txt + t1_sym_census/t1_disasm_family/t1_caller_census*/
  t1_wrappers_decode*/t1_ctx484_census/t1_decode_sim_init/t1_unaligned_census/
  t1_plug_callbacks/t1_wrappers_decode3/t2_sim_initialization/t2_order_decode/
  t2_lowva_bytes (local tool outputs) + t1_server_dcl_sim_evidence/
  t1_server_line_slices/t1_server_build_link_evidence/t1_server_usim_mak
  (raw ssh transcripts).
- Rollback anchors intact: r219b f85ff9a5 + DB 1ca5dce3; r226 de22ce71
  /sdcard staging; r228 06997396 ON DEVICE.
