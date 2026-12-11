# REPORT.md — phase-316-r236-ctx-gated-initializer (OPT-B1 build)

Date: 2026-11-09 · Folder: `D:/htc-modem/modem-ver-237/` · Build round: **r236**
Laws held: ZERO device contact · server minimal-edit with .orig backups · every
claim cites real tool output · DELIVERABLE-FREEZE (md5s declared once in
`logs/00_md5s.txt`, artifacts untouched after) · never flash (Hermes-only).

---

## 0. Deliverables (FROZEN — `logs/00_md5s.txt`)

| artifact | md5 | bytes |
|---|---|---|
| `r236.img` | `9c6cb815ed68342a90a603c4dc98deb7` | 9,001,304 |
| `r236.elf` | `4f0845b710c76eabd4f65160be0f0fa9` | 14,814,272 |
| `BPLGUInfoCustomAppSrcP_MT6795_S00_MOLY_LR9_W1423_MD_LWTG_MP_V24.r236` (PAIRED HIAU-flavor DB) | `4ea3c50f785c701341e52cef82d3e60d` | 7,930,708 |
| `r236.payload.mdbin` | `743a4c6ca1a30bdb88992c1a7026b702` | 9,001,004 |

Packed from the boot-proven donor envelope **r211k 8cc96e41** (hdr64 SSSS /
family ba376865 / @0x3C = 8994188 constant + payload + trailer236 — verified by
checker G02). 4/4 server-vs-local md5 MATCH (`logs/04_finish_r236.out.txt`).
Build log `r236_new.log` (server copy of the HIAU-shell FULL clean build;
`Done.` marker, zero non-benign errors, LCSH absent, MT6795_HIAU present).
Note: the local build-runner log `logs/03_build_r236.out.txt` is truncated
(120 s client timeout during polling) — the remote build itself completed and
all STEP 3 gates re-ran green in `logs/04_finish_r236.out.txt`.

---

## 1. T1 decode evidence (r234.elf 23a819bc, fresh on this round)

### 1.1 The hook gate (T1a) — `htc_imsi_try_fill` @0x6A7494 (156 B r234)

Re-derived from raw bytes (`logs/t1a_hook_gate_r234.out.txt`):

```
ldrb r4,[my_imsi_valid 0xF39A5B2F]; bne exit      (valid-latch early exit)
++fill_ticks (0xF39A5B34); cmp #0x3B / #0x3D      ({60,61} window, close-forever)
m[16] = 6F07/9/3F00/7F20 request build
mov r0,r4 (=0) ; ldr r1,=0xF37684A0 ; bl sim_get_ps_info(0x4E3910)   (D2')
usim_initialization once-gate (usim_init_done.7024)
l4c_smu_read_sim_req(0,15,r122_para,16,r122_path,0)
```

The window (`fill_ticks` free-runs and fires ONLY at 60/61) is the r234
defect: the initializer runs once, very early, with a still-zeroed ctx.

### 1.2 The accept predicate (T1a) — `sim_check_card_exist` @0x4DFA96 (0x2C)

Byte-exact decode (`logs/t1a_hook_gate_r234.out.txt`, `t1a2_gate_sites_r234.out.txt`):

```
ldrb.w r3,[r0,#0x569]; cmp r3,#1; beq -> mov r0,r3 ; bx lr      ACCEPT 1
ldrb   r3,[r0,#0x13];  cmp r3,#1; beq -> movs r0,#0 ; bx lr     REJECT
                        cmp r3,#4; beq -> movs r0,#0 ; bx lr     REJECT
ldrb.w r0,[r0,#0x568]; adds.w r0,r0,#-1; it ne; movne r0,#1     ACCEPT iff [0x568]!=1
```

**Accept(1) ⇔ `[ctx+0x569]==1` OR (`[ctx+0x13]∉{1,4}` AND `[ctx+0x568]!=1`).**
Call-site polarity (ground truth): `sim_al_reset` @0x4F4720 `cmp r0,#0; beq
<bail>` and `sim_al_select_id` @0x4F39AC `cmp r0,#0; beq <bail>` — non-zero
return = card exists = proceed. 79 BL sites gate on this predicate
(`logs/t1b9_census_final.out.txt`).

**INBOX gate formula mapping (exact):** fire when `[ctx+0x569]==1` (first
accept branch — guaranteed accept) OR `[ctx+0x13] NOT IN {0,1,4}` (1/4 are the
decoded reject classes; 0 is the zeroed/boot class — BSS + sim_init
@0x4E6448/0x4E6458 zeroes +0x568/+0x569 + sim_init_card_dependent_context
@0x4E62FC writes `[0x13]=0` and memsets ctx+0x490 to 0xFF — so 0 is never a
trusted card-ready signal). The formula fires exactly on guaranteed-accept
states and never on the zeroed ctx. CONFIRMED — not contradicted.

Disclosed correction vs phase-315: the phase-315 card-exist slice contained a
2-byte disalignment (ghost `adds r5,#0x69`, wrong stride after `ldrb.w`); the
predicate above is the corrected byte-exact reading. The RCA conclusion
(initializer fired on a non-card-ready ctx → zero-IMSI served → pre-emption
lock `[ctx+0x0D]=1` @0x4E3E28 → IND dropped @0x493A6A) is unchanged; the exact
tick-60 bail layer may sit deeper than card-exist (which reads accept at
all-zero), but the fix — do not fire until the sim task's own card-status flow
marks the ctx ready — is precisely what OPT-B1 implements.

### 1.3 The writer set (T1b) — gate fields populate WITHOUT our help

(`logs/t1b2_writers_v2.out.txt`, `t1b3_census_v3.out.txt`, `t1c2_decode.out.txt`,
`t1e_align_probe.out.txt`)

- **ctx+0x569 writers** (imm12 census, image-wide): card-IN handler writes
  `strb.w r6(=1),[r4,#0x569]` @0x4E4586 and card-OUT writes `strb.w r6(=0)`
  @0x4E45DC, both inside the anon card-status handler @0x4E4538 (dispatched
  from the sim task msg loop — no direct BL anywhere = computed dispatch;
  the handler reads payload[5] and the pre-state `[ctx+0x13]==1`);
  plus the reset/zero writer @0x4E6458 inside `sim_init` @0x4E63FC
  (`strb.w r7(=0)`), which also registers the plug-in/out callbacks INTO the
  ctx (`str 0x4F1EFD→[ctx+0xA5C]`, `str 0x4F1E19→[ctx+0xA60]`) and zeroes
  +0x568/+0x484/+0x488/489/48A.
- **ctx+0x13 writers**: `sim_init_card_dependent_context` @0x4E62FC
  (`strb r5(=0)`), card-OUT handler @0x4E45FC (`strb r7,[r4,#0x13]`),
  `sim_set_testsim` (class 3), plus minor sites — census in
  `t1b4_census_v4.out.txt` (47 imm5 sites region-wide; ctx-carriers isolated).
- **Non-circularity (STOP RULE check)**: the ONLY two callers of
  `sim_get_ps_info` image-wide are `sim_initialization` @0x4E3E94 (legit,
  closed-lib) and our hook @0x6A74E8 (r234) — validated-BL census,
  `t1b9_census_final.out.txt`. The +0x569 writer chain lives in the sim task's
  card-status/msg flow (ICC-event-driven), NOT downstream of
  sim_get_ps_info. ⇒ the gate fields populate on real card events
  independently of our initializer. **STOP RULE NOT TRIGGERED.**
- **Not-my-latch evidence**: `my_imsi_valid` has REAL writers in this obj
  (`strb #1` @0x6A7598-region and @0x6A7636 — the read-cnf capture completion
  paths, `t1e_align_probe.out.txt`) and a reader (`htc_cimi_read_imsi_thunk`
  @0x6A73DC). ⇒ the fired latch is a NEW private static `r236_fired`
  (r236 @0xF39A5B38, checker G16), never touching `my_imsi_valid` semantics.

### 1.4 The tick source / late-tick proof (T1b)

- `sim_get_logicalNum_from_app` @0x6A690C (60 B): **the hook's sole BL caller**
  (`bl 0x6A7494 @0x6A6910`).
- ITS callers: **11 BL sites in 0x10A366..0x10A884** — the L1sim/ICC driver
  veneer block: DRV_ICC_interface_init, L1sim_Cmd_All, L1sim_Reset_All,
  L1sim_PowerOff_All, L1sim_Get_Card_Info_All, L1sim_Select_Prefer_PhyLayer_All,
  L1sim_Enable_Enhanced_Speed_All, L1sim_Get_CardSpeedType,
  L1sim_Set_ClockStopMode_All, sim_toutTest_al, sim_queryGet9000WhenSelect
  (function resolution banked from phase-315 census2; byte sites re-proven on
  r234 in `t1b9_census_final.out.txt` and on r236 in checker G11).
  `L1sim_Cmd_All`/`L1sim_Reset_All`/`L1sim_Get_Card_Info_All` are the ICC
  command APIs — they run per APDU/EF transaction and per reset/card-info
  event, i.e. continuously while the MD lives (r234/r233 soaks: md_s=1 ttyC2
  healthy, cp2_fd sim_info_req writes, RILD polling).

## 1.5 GATE-ORDERING proof (the critical proof)

Claim: the close-forever window cannot strand the new gate.

1. **Window removed** — the compiled hook has NO `cmp #0x3B/#0x3D` (checker
   G12; decode `07_gate_full_316.out.txt` H1). `fill_ticks` remains as a
   free-running counter (`adds #1`, no compare) — zero behavioral effect,
   kept for soak cadence observability. Justification vs "remove entirely":
   keeping the counter preserves runtime observability of hook-call cadence
   at zero cost; the compare bytes are what gated wrongly, and they are gone.
2. **Gate open until fired** — `r236_fired` (new static, set only on the fire
   path). Before firing, EVERY hook invocation re-evaluates the ctx gate;
   after firing, the initializer block is skipped forever (one-shot law).
3. **Fire condition = accept class**: `[ctx+0x569]==1 || [ctx+0x13]∉{0,1,4}`.
   On a good card the sim task's plug-in flow sets `[ctx+0x569]=1`
   (anon handler @0x4E4586) BEFORE/at card detection; from that moment the
   gate is open and the NEXT ICC operation re-enters
   sim_get_logicalNum_from_app → hook → fires. The 11 ICC entry points are
   per-command APIs, so the hook is re-invoked for the life of the MD — a
   late-opening gate cannot strand (ICC layer active is soak-corroborated:
   md_s=1 steady on r233/r234 boots past 3400 s).
4. **Never fires on the zeroed ctx**: at boot, sim_init zeroes +0x569/+0x568
   and init_card_dependent_context zeroes +0x13 and the IMSI slot (0xFF
   memset) — the gate reads `[0x569]==0`, `[0x13]=0` → NO fire. This is the
   r234 defect class eliminated by construction.
5. **Ordering vs the pre-emption lock**: the lock (`[ctx+0x0D]=1`) was set BY
   the premature r234 firing; with the gate held, the lock is not set until a
   card-ready ctx exists, so the first real IMSI read takes the slow path.

## 2. T2 edit evidence

File: `custom/modem/common/ps/custom_imsi_thunk.c` (OUR file ONLY).

- as-found md5 `71e38bffc6086f90784d7a41f3760cbb` (= phase-314 frozen state,
  verified server-side before edit) → backup `.orig-316` (byte-exact,
  `logs/02_apply_edit_316.out.txt`)
- post-edit md5 `2f4fb1eae90a0def78a5a7bc4430e583` (installed + verified;
  local candidate `scripts/custom_imsi_thunk.c.r236`, md5 identical)
- kept intact: `usim_initialization(0, 0)` once-latch + `l4c_smu_read_sim_req`
  (checker G12; token census in apply log)
- edit content: `{60,61}` window REMOVED; `++fill_ticks` free-running;
  new `static volatile kal_uint8 r236_fired`; ctx gate
  `(sim_context_g[0x569]==1) || (cls!=0 && cls!=1 && cls!=4)` with
  `cls = sim_context_g[0x13]`; file-scope `extern kal_uint8 sim_context_g[]`.
  D2' call shape unchanged: `sim_get_ps_info(0, (kal_uint32)sim_context_g)`.
- first apply attempt REFUSED by the token census gate (`r236_fired` count
  3≠4) — nothing touched; corrected count, re-applied clean (gate worked as
  designed, disclosed).
- make.ini: as-found HIAU `861277b6` backed up `.orig-316`, content UNCHANGED
  (HIAU is the target flavor), restored byte-exact at phase end
  (`logs/08_makeini_restore_316.out.txt`). nvram untouched `86dd8800`.

## 3. T3 build

HIAU-shell pipeline (cloned from the proven phase-314 scripts): `perl make.sh c`
(clean) + `PERL5LIB=$PWD:$PWD/tools/perl perl make.sh new` FULL build;
error gate (zero non-benign, whitelist kal_error_str) + `Done.` marker +
flavor guard (LCSH absent / MT6795_HIAU present, 85 refs) — all green
(`logs/04_finish_r236.out.txt`; build log `r236_new.log`, clean log
`logs/r236_clean.log`). Pack per the container law from donor r211k
(`scripts/r236_pack.py`, identical byte logic to r234_pack). 4/4
server-vs-local md5 MATCH.

## 4. T4 gates (all cited in logs/)

- **ELF diff classification** (`05_gate_elf_diff_316.out.txt`): 41444/41444
  functions on BOTH ELFs, 0 added, 0 removed (checker G04, STT_FUNC level).
  The hook grew 156→184 B (+28) → the linker re-flowed the image downstream:
  628,870 differing bytes / 94,614 hunks, dominated by 1-byte hunks
  (54,514) — the re-layout signature.
- **Lockstep analysis** (`06_gate_lockstep_316v4.out.txt` + correction trail):
  18,359 of 19,228 byte-drifted functions proven pure branch/literal
  re-loc with a validated shift map (dominant deltas +32/+64 — the hook-growth
  shift); the residual "drift" rows were artifacts of pool-halfword/misaligned
  reads, superseded by the definitive per-function check below.
- **Definitive pool-only verification** (`07_gate_full_316.out.txt` §I): ALL
  10 boot-critical DIFFERS functions (sim_get_ps_info, sim_al_reset, sim_init,
  sim_init_card_dependent_context, sim_plug_in/out_call_back,
  sim_get_logicalNum_from_app, DclSIM_Open, DclSIM_Control, sim_task_main)
  are **pool-only drift — code bytes byte-identical**, pool word deltas ∈
  {+32, +64, 0}. sim_check_card_exist and sim_main are BYTE-IDENTICAL.
- **G1** custom_configmem real body PASS (bytes @0x6A3790 unchanged, VA
  stable). **G2** join @0x109F34 = `f1f290ea` PASS.
- **G3** sim_get_ps_info callers == {sim_initialization @0x4E3E94, hook
  @0x6A7500}; hook call ARG B literal = `0xF37684A0` PASS.
- **H-gates**: window ABSENT; `[ctx+0x569]`/`[ctx+0x13]` reads present;
  `r236_fired` latch referenced (0xF39A5B38); accept/reject compare structure
  present; usim_initialization (0x4F0068) + l4c_smu_read_sim_req (0x392838)
  calls intact. my_imsi_valid now @0xF39A5B1F (statics re-ordered by the new
  latch — pool word matches EXACTLY, `probe_statics.py`).
- **Checker (CHECKER-LAW, run AFTER all writes)**:
  `offline_check_phase316.py` → **16/16 PASS, 0 FAIL, rc=0**
  (`logs/offline_check_phase316.out.txt`).

## 5. Expected soak signature (Hermes flash + soak)

Card init completes → gate opens → initializer fires ONCE with a card-ready
ctx → EF reads execute (6F07/IMSI via the sim task, this time with
card-ready +0x569/+0x13) → real IMSI into ctx+0x490 → 0x55B/PS-info carries a
valid IMSI → `nwsel_ctrl_sim_ready_ind_handler` ACCEPTS (no more invalid-IMSI
drop @0x493A6A) → **SIM READY** → ICCID served → RILD init completes (the
"initialize not completed, wait for 200ms" loop stops) →
`gsm.version.baseband` populates → `gsm.sim.state = READY`, signal bars
follow registration.

Observable markers expected: ICC/card-status events appear AP-side (plug-in /
card-status / ICC unsol lines in radio buffer — absent on r234), zero-IMSI
serving replaced by the real IMSI (ATD/AT+CRSM paths see a live card), and no
new assert class (the ctx is genuine, so DclSIM_Control handles stay valid —
zero 740 expected, as on r233/r234).

## 6. Failure classes

- **(a) ctx never card-ready** (soak = r234-parity silence: no card events,
  SIM NOT_READY, baseband empty, no new asserts): NOT a regression — the gate
  simply never opened ⇒ card-DETECTION RCA next (ICC plug-in path /
  card-detection layer), per Hermes adjudication B2 stays shelved until this
  class fires on a known-good card.
- **(b) fires but reads still fail** (gate opened — check via a non-zero
  fill_ticks advance past the old fire tick + card events AP-side — yet IMSI
  still zero/IND dropped): ICC/EPHY-layer RCA with mdlogger (APDU transport
  failing at the physical/command layer).
- **(c) 740 returns** (dcl_sim.c:740 assert frames reappear): timing class ⇒
  OPT-B3 DclSIM_Open(0x1401,0) handle repair — arg0 MUST be 0x1401, NEVER
  (0,0) (phase-309/313 law).

## 7. Rollback note

- Current on-device stack (stable, LOCAL VERIFIED): **r234 img `03e1ce4a` +
  PAIRED HIAU DB `1f9b972d`** — one-swap rollback from `/sdcard`.
- r233 stack: img `02857848` + DB `1ca5dce3` (one-swap on /sdcard).
- r228: img `06997396` + r219 BPLGU `1ca5dce3` (LOCAL VERIFIED,
  modem-ver-229/ + modem-ver-219/).
- r236 ships PAIRED with its fresh HIAU BPLGU DB `4ea3c50f` — flash img+DB
  together (PAIRING LAW); if r236 verdict is negative, one-swap back to the
  r234 stack above.

## 8. Zero-contact declaration

No adb, no serial, no COM, no flash, no reboot by this worker this phase.
Phone untouched (Hermes-owned). Server edits confined to
`custom_imsi_thunk.c` (+ .orig-316) and `build/make.ini` (.orig-316 backup,
restored byte-exact `861277b6`; nvram `86dd8800` untouched) — checker G15.
