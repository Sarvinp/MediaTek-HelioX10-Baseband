# phase-314-r234-restore-initializer-build — REPORT.md

Folder: D:/htc-modem/modem-ver-236 | Worker: opencode | Date: 2026-11-09
Claim: CLAIMED_phase314.txt (10:0x) | Checker: offline_check_phase314.py →
logs/offline_check_phase314.out.txt (**38 PASS / 0 FAIL, rc=0**, final re-run AFTER all writes — CHECKER-LAW).
Mode: **BUILD DONE — r234 = corrected D2′ restore (OPT-1), full HIAU clean rebuild, 4/4 md5 MATCH. NO flash (Hermes-only).**
DELIVERABLE-FREEZE LAW honored: logs/00_md5s.txt declared once; nothing touched after.

---

## 1. Edit evidence (T1)

Single file changed on the server tree: `custom/modem/common/ps/custom_imsi_thunk.c`.
Everything else byte-untouched (nvram 86dd8800 verified pre+post; make.ini verified
byte-exact restored; `pgrep make.sh` GONE at end — logs/17_final_tree_state.out.txt).

Edit chain (all md5-verified, md5-gated scripts refuse on mismatch):

| step | tool | thunk md5 | evidence |
|---|---|---|---|
| as-found | — | `0dd7b85b` (phase-309 live state) | logs/01_tree_state_pre.out.txt; backup `.orig-314` = as-found |
| edit | scripts/apply_edit_314.py | → `25d7b31f` | logs/03_apply_edit_314.out.txt (first run) |
| **fixup** | scripts/apply_edit_314_fixup.py | → **`71e38bff` (FINAL)** | logs/03_apply_edit_314.out.txt (appended) |

The fixup is disclosed in full: the first edit's replacement comment was missing
its closing `*/`, so the trailing note lines (`usim_initialization(0,0) + l4c_smu_read_sim_req
below are … */`) parsed as CODE → `custom.a` Error 1 (undeclared sim_context_g,
implicit sim_get_ps_info/usim_initialization, `expected ';' before 'below'` —
logs/08_custom_log_err.out.txt). The build script's error gate REFUSED to
package the failed build (correct behavior — logs/06 attempt 1). The fixup
closed the comment properly; final block (server lines 157-178, logs/17):

```c
        /* phase-314 (r234): R124 STEP-1 mechanism RESTORED with the ... */ 
        {
            extern void sim_get_ps_info(kal_uint32 a, kal_uint32 b);
            extern kal_uint8 sim_context_g[]; /* 0xF37684A0, 0x14E0 */
            sim_get_ps_info(0, (kal_uint32)sim_context_g); /* ctx=ARGB */
        }
        /* usim_initialization(0,0) + l4c_smu_read_sim_req below are
           KEPT intact (working part of R124/R128). */
```

Kept intact as mandated: `usim_initialization(0,0)` (token count 1 in the call
below the block) and `l4c_smu_read_sim_req` (3 references) — verified by the
edit script's own token counts + checker T2. `.orig-314` = true as-found
(`0dd7b85b`), never modified by the fixup (fixup is md5-gated on the
intermediate state and creates no second backup — backup chain documented).

## 2. Build (T2) — HIAU-shell pipeline, flavor-consistent

Pipeline = phase-309 law, adapted to the HIAU flavor (per dispatch):
- **make.ini discipline**: as-found `861277b6` IS the HIAU flavor → backed up to
  `.orig-314` (makeini_ops_314.py backup), content UNCHANGED this phase, restored
  byte-exact at end and verified (`RESTORE OK … 861277b6`, logs/11).
- **CLEAN + FULL**: `perl make.sh c` (clean, ~15s) then `perl make.sh new`
  (full, ~1.5 min) with `PERL5LIB=$PWD:$PWD/tools/perl` env fix.
- **Error gate**: zero non-benign errors (`grep Error|: error:` minus kal_error_str),
  `Done.` marker present, **flavor guard: log references MT6795_HIAU and NOT
  LCSH6795_LWT_L** (guard flipped vs phase-309 for this flavor).
- **Pack**: r234.img = hdr64 + payload + tail236 from the boot-proven donor
  envelope r211k `8cc96e41` (uploaded md5-verified; header SSSS/family ba376865/
  @0x3C=8994188 constants asserted by the packer — scripts/r234_pack.py).
- **4/4 server-vs-local md5 MATCH** (build_r234.sh STEP 7):

| artifact | md5 | size |
|---|---|---|
| **r234.img** | **`03e1ce4a56b08e740cd267331c633228`** | 9001272 B |
| **BPLGU…V24.r234** (PAIRED HIAU DB) | **`1f9b972d737408daaefc29936d7bec95`** | 7930724 B |
| r234.elf | `23a819bc64740d92f7e81935c1d802c5` | 14814229 B |
| r234.payload.mdbin | `0c75a0ea010122123130daa82b88a110` | 9000972 B |

Build log: logs/06_build_r234.out.txt (+ first-attempt refusal in the same file,
component error detail logs/08). r234_new.log + r234_clean.log fetched into the
folder/logs.

## 3. Flavor / DB pairing rationale

- **HIAU img + HIAU DB = one flavor**. The phase-312 OPT-A experiment proved DB
  flavor is NOT the SIM blocker on the LCSH r233 platform; the phase-313 decode
  proved the initializer's starved context IS. r234 is the HIAU-flavor line
  (r219/r228 lineage flavor — the phase-309 "original diff gate" is executable
  this time because r234.elf and r219.elf are the same flavor: 41444/41444
  functions matched by name, 41408 byte-identical).
- The donor envelope (r211k 8cc96e41) is flavor-neutral container chrome
  (hdr64/tail236 constants per the VERBATIM header law) — the payload carries
  the flavor; the DB pairing carries the diagnostic decoding (HIAU BPLGU pairs
  with the HIAU ELF, matching the r219/r228 anchor lineage 1ca5dce3).
- Rollback note: the device currently runs the LCSH r233 img 02857848 + DB
  1ca5dce3 (Hermes-owned). If r234 flashes, the PAIRED DB MUST ship with it
  (pairing law). One-swap rollback to the r233 stack stays on /sdcard + PC.

## 4. T3 gates — all cited from real tool output

### GATE-a: ELF diff vs r219.elf `27e6aa3a` — CONFINED to the custom_imsi_thunk obj
- Census (scripts/gate_elf_diff_314.py → logs/12_gate_elf_diff.out.txt):
  41444/41444 functions matched by name; **41408 identical** (VA+size+bytes);
  9 shifted (+4); 27 byte-diff anomalies; **0 removed, 0 added**.
- Instruction-level classification (scripts/gate_elf_diff_insn_314.py →
  logs/14_gate_elf_diff_insn.out.txt): **26/26 non-hook anomalies = PURE-RELOC** —
  lockstep capstone decode shows identical instruction counts, mnemonics and
  registers; only branch/literal TARGET addresses differ by exactly **+4**
  (downstream of the hook's 152→156 B growth). Examples: `_idcCmdWrite` 23 instr,
  only `bl 0x6A78C0→0x6A78C4`; `DclGPIO_Control` 182 instr, only ±4 branch targets.
- The single content change = `htc_imsi_try_fill` itself (152→156 B, at the same
  VA 0x6A7495 — the D2′ call) — GATE-b below.
- Object-symbol census (logs/16_object_census.out.txt): **3 MOVED objects, all
  thunk-file statics** (`fill_ticks` +4, `my_imsi_valid` +16, `r112_m2_fired` +50
  re-pack); ADDED/REMOVED = the same statics with **renumbered compiler suffixes**
  (`usim_init_done.7022→.7024`, `r122_para.7028→.7030`, `r122_path.7027→.7029`) —
  the phase-262 "static suffix renumbers only" precedent. The +16 pointer-literal
  deltas in three custom-obj functions (htc_read_sim_lrsp_impl,
  htc_cimi_read_imsi_thunk, DclIDC_Initialize — all with **identical instruction
  streams**) reference `my_imsi_valid`, the moved thunk static.
- **VERDICT: PASS — diff confined to the custom_imsi_thunk obj** (code = pure ±4
  reloc; data = thunk statics only; nothing outside the obj changed).

### GATE-b: restored-call semantics == D2′ (arg A=0, arg B=&sim_context_g)
- scripts/gate_call_semantics_314.py → logs/13_gate_call_semantics.out.txt.
- r234.elf `htc_imsi_try_fill` (VA 0x6A7495, 156 B) — sole `bl 0x4E3910` site:
  ```
  0x6a74e4  mov  r0, r4            ; ARG A = 0 (hook gate cmp r4,#0/bne proves r4==0)
  0x6a74e6  ldr  r1, [pc, #0x38]   ; ARG B <- literal pool
  0x6a74e8  bl   0x4e3910          ; sim_get_ps_info
  ```
  literal word @0x6A7520 = **0xF37684A0 = &sim_context_g** (symtab: STT_OBJECT,
  size 0x14E0 — matches the phase-313 decode exactly).
- r219.elf contrast (lineage poison): SAME call site (`mov r0,r4; bl`) with **NO
  r1 setup at all** — ARG B = uninitialized register leftover; exactly the
  phase-313 §1.5 poison mechanism r234 removes.
- **VERDICT: PASS — restored-call bytes/semantics == D2′.** (Compiler chose
  `ldr`-literal for the context address instead of movw/movt — value-identical.)

### CHECKER-LAW
offline_check_phase314.py run **AFTER all writes**: deliverable md5s, img
container structure (hdr/payload/tail byte-identity vs donor), edit chain
(0dd7b85b→25d7b31f→71e38bff), build-log gates (4/4 MATCH, flavor guard, error
gate incl. the disclosed first-attempt refusal), make.ini backup+byte-exact
restore, GATE-a census+insn+object logs, GATE-b literal+verdict+r219 contrast,
final tree state, anchors → **logs/offline_check_phase314.out.txt: 38 PASS / 0 FAIL**.

## 5. Expected soak signature (what Hermes should watch)

Primary expectation (if the starved-initializer RCA is complete):
1. **SIM state machine advances** (real ctx drives the sim_read batch + inline
   sim_task_main dispatches) → **ICC served → ICCID read**.
2. RILD init completes → radio-log `RILD initialize not completed, wait for
   200ms` loop ENDS.
3. `gsm.version.baseband` populates; `gsm.sim.state` → **READY**.
4. Zero 3661119; boot stable; md_s reaches UP; CCCI traffic starts.

Failure classes and what each would prove:
- **dcl_sim.c:740 type(5) asserts return** → DCL handle-table magic stamped
  LATER than the thunk tick-60 window (timing class) → OPT-2 (D2′+D3′:
  `DclSIM_Open(0x1401,0)` handle repair at ctx+0x484 — NOTE arg0 MUST be
  0x1401, `(0x1401,0)` not `(0,0)`, per the phase-313 D3 datum).
- **Still silent early-stop** (md_s frozen, no CCCI) → real-ctx initializer has
  a second dependency (e.g. pre-CCCI NVRAM read) → escalate with IDA on r234.elf.
- **3661119 returns** → fresh-HIAU-rebuild wall class live → composite
  re-derivation phase (phase-309 REPORT §4 promotion path).

## 6. Rollback note

- Device stack right now (Hermes-owned, untouched by this phase — ZERO device
  contact held): r233 LCSH img `02857848` + DB `1ca5dce3` (OPT-A re-pair).
- Rollback anchors LOCAL+VERIFIED: **r228.img `06997396`** (modem-ver-229/) +
  **r219.bplgu `1ca5dce3`** (modem-ver-219/) — Hermes re-hashed this sweep per
  INBOX; r226 `de22ce71` on /sdcard. One-swap rollback ready.
- In-folder: r234.img + PAIRED DB + elf + payload + frozen declaration
  (logs/00_md5s.txt). If Hermes gates fail, nothing on the device changed.

## 7. Laws held

- ZERO device contact (no adb/serial/COM) — phone Hermes-owned; NO flash by
  opencode.
- Server minimal-edit discipline: ONE file edited (thunk), md5-gated scripts,
  `.orig-314` backups for thunk AND make.ini; make.ini restored byte-exact
  (verified twice); tree ends phase with D2′ live (`71e38bff`) + nvram pristine.
- DELIVERABLE-FREEZE LAW: md5s declared once (logs/00_md5s.txt); artifacts
  untouched after declaration; checker re-run after ALL writes.
- Every claim cites real tool output: scripts/ (edit+fixup, makeini ops, build,
  pack, 3 gate scripts, state probes) + logs/ (17 transcripts + checker).
- INBOX re-checked before closure: the 10:0x phase-314 dispatch remains the top
  entry — executed as written.
