# phase-308 REPORT — r232-dcl-datums-inplace (A-prime IN-PLACE JOIN CAPTURE)

Folder: `D:/htc-modem/modem-ver-233/` (claimed `CLAIMED_phase308.txt` 06:05).
Base: r228.img `06997396b24e8e1f487491132718d51e` (ON DEVICE) + r219.elf `27e6aa3a3618f75cf66c61eebd9a0e8e` (local decode authority).
Deliverable: **r232.img `75e57b51dcf39ce475031610eb5f1621`** (9001272B, build deterministic — double-run identical).
Verify chain: **offline_check_phase308.py 39/39 PASS rc=0, one-shot** (`logs/offline_check_phase308.out.txt`).
Byte-diff vs r228: **3 changed bytes** (of 4 written; byte 0x109F75 written-unchanged), ALL inside the single declared window img [0x109F74, +4) = VA 0x109F34.

---

## 1. T1 — print-plumbing decode (all from local r219.elf + r228.img; r228 == ELF on every region cited)

### 1.1 The fail-join and its call (t1a log)

```
0x109EFC  push {r4, r5, r6, lr}        ; frame: [sp+0]=r4 [sp+4]=r5 [sp+8]=r6 [sp+0xC]=lr
0x109EFE  mov r4, r0                   ; r4 = handle  (LIVE at join)
0x109F00  mov r5, r1                   ; r5 = cmd     (LIVE at join)
0x109F02  mov r6, r2                   ; r6 = arg2 buffer
0x109F04  cbnz r0 -> 0x109F1C          ; NULL handle -> "Invalid 'handle'" print + -6 (ABSENT in soak)
0x109F1C  ldr r3,[r0]                  ; guardHead
0x109F1E  cmp.w r3,#0x5A5A5A5A
0x109F22  bne 0x109F2C                 <- FAIL ROUTE 1 (r3 = actual head word)
0x109F24  ldr r3,[r0,#0x18]            ; guardTail
0x109F26  cmp.w r3,#0xA5A5A5A5
0x109F2A  beq 0x109F38                 ; pass; beq-not-taken FALLS THROUGH <- FAIL ROUTE 2 (r3 = actual tail word)
0x109F2C  ldr r0,[pc,#0x4C]            ; r0 = 0x006CD1D5 -> string @0x6CD1D4 = " 0"  (ASSERT(0) expr literal)
0x109F2E  mov.w r2,#0x2E4              ; r2 = 740 (line)
0x109F32  ldr r1,[pc,#0x4C]            ; r1 = "driver/devdrv/usim/src/dcl_sim.c"
0x109F34  blx 0x3FB458                 ; __kal_assert_fail_line_veneer  <- PATCH SITE (4B)
0x109F38  ldr r3,[r4,#0x14]            ; pass path (UNTOUCHED)
```
Join block = [0x109F2C, 0x109F38), 12B; sp = entry-16, unmodified (single push, no sub-sp).

### 1.2 The call chain (t1b/t1c logs)

- `0x3FB458` (8B, **ARM mode**: `e51ff004` = `ldr pc,[pc,#-4]`, literal word `0x700397AD`) — pure tail-trampoline, LR and r0–r3 pass through. So the join CALLS `kal_assert_fail_line` (Thumb, even entry 0x700397AC; symtab st_value 0x700397AD carries the Thumb bit — odd-address decodes are off-by-one, t1b log documents this trap).
- `kal_assert_fail_line @0x700397AC`: `push {r3,lr}; ldr r3,[pc,#0xC]; str.w lr,[r3]` (records the assert site in a global) **`movs r3,#3`** (internal type tag) → `blx __kal_assert_fail_specific_veneer` → `kal_assert_fail_specific(r0=expr, r1=filename, r2=line, r3=type)`.
- `kal_assert_fail_specific @0x37C814`: prologue saves r4=expr, r5=filename, r7=line, r6=type (`add.w r8,sp,#0x3C; ldrb r6,[r8],#4`); dispatches `tbb [pc,r2]` on `r2 = type-1` over the 6-entry table at 0x37C83E = `03 34 15 18 23 2E`:
  | type | branch | semantics |
  |---|---|---|
  | 3 (= **_line**, this site) | 0x37C868 | **`movs r0,#0; strb r0,[r3]; b 0x37C8A8`** → r1=r2=r3=r0=**hardcoded zeros** |
  | 4 (= _ext) | 0x37C86E | `ldm.w r3,{r1,r2}; ldr r3,[r3,#8]; movs r0,#0` → paras = 3 words from the caller-frame arg pointer |
  | 5 (=_dump) | 0x37C884 | 4-word variant |
  | 1,2,6 | 0x37C844 / 0x37C8B4-ish / 0x37C89A | legacy/dump/zero variants |
- Para publish tail (0x37C8EA–0x37C922): `str r5,[g+4]` (filename), `str r7,[g+8]` (line), **`str r1,[g+0x10] / str r2,[g+0x14] / str r3,[g+0x18] / str r0,[g+0x1C]`** (para0/1/2/3), then pushes para0–3 as vararg stack words + `ldm.w r4,{r0,r1,r2,r3}` and calls `assert_common @0x37E624` — the printer. `assert_common` reads para0/1/2 from its stack args ([sp+0x4C/0x50/0x54]), computes the printed type **independently** (0x37E67A–0x37E68E: 5, or 10 only if para0 == pool-sentinel AND all three equal), builds the record {type byte, flag, *filename, *line, para0, para2, para3} and prints — the observed `exception type(5):ASSERT / filename = dcl_sim.c / line = 740 / para0 = 0, para1 = 0, para2 = 0`.
- **The 0/0/0 is branch-hardcoded** (type-3 zeros), not stack garbage: no join-side register can reach the printed slots through the _line path.

### 1.3 The carry mechanism (the T1 confirmation)

`kal_assert_fail_ext @0x700397C0` (type **4**): prologue `push {r0,r1,r2,r3,r4,lr}` → frame 0x18 below the caller's sp; then
```
str r3,[sp]           ; slot0 := incoming r3
ldr r3,[sp,#0x18]     ; caller stack word [caller_sp+0]
str r3,[sp,#4]        ; slot1 := caller stack word 0
ldr r3,[sp,#0x1C]     ; caller stack word [caller_sp+4]
ldr r4,[pc,#0x10] ; str lr -> site global ; movs r3,#4 ; blx specific
str r3,[sp,#8]        ; slot2 := caller stack word 4
```
The type-4 branch then reads its paras from argptr = ext's incoming sp (derived exactly: specific's argptr = specific_sp+0x40 = ext_sp): **para0 = [ext_sp+0] = incoming r3, para1 = [ext_sp+4] = caller word 0, para2 = [ext_sp+8] = caller word 4.**

Called from THIS join, "caller_sp" is DclSIM_Control's own frame: `[join_sp+0] = saved r4 = HANDLE`, `[join_sp+4] = saved r5 = CMD`. r0/r1/r2 (expr/filename/line) pass through ext's registers **untouched**. Therefore:

> **Swapping the join's `blx 0x3FB458` → `blx 0x3FAB68` (the 8B ext-veneer, same `ldr pc,[pc,#-4]` shape, literal `0x700397C1` → `kal_assert_fail_ext`) makes the SAME assert print para0/1/2 = [failed-guard-word, handle, cmd].** The datums come from the already-in-place frame — ZERO stack manipulation, ZERO new code, assert fires identically.

Paras decoded per soak delta:
- **para0** = the raw failed guard word — route 1 → `[handle+0]` actual head value (≠0x5A5A5A5A); route 2 (fall-through) → `[handle+0x18]` actual tail value (≠0xA5A5A5A5). Names WHICH guard failed and the corrupt datum.
- **para1** = handle — the bogus DCL context pointer (phase-305: NULL+K image-byte sub-path → small VA; BSS-ptr → record corruption; 0xF295B8xx → simResource post-open corruption).
- **para2** = cmd — wrapper id: 0=reset_api 0x4F1C76-class, 1=cmd_api, 3=get_card_info, 6=set_clk_stop, 8=get_speed, 9=query_9000 (phase-305/306 banked).

### 1.4 Census + liveness

- Byte-exact calibrated-BLX census (t1e log): **13,022** call sites hit the two line-veneers image-wide (this is THE assert path); our patch changes exactly one of them (0x109F34). The other two DclSIM_Control asserts (0x109F46, 0x109F66) still call the line-veneer (checker g13).
- Ext veneers are heavily live: **3,850** call sites into {0x3FAB68, 0x3FA5F8} in PT0 (checker g24), e.g. 0x2CDC / 0x2D50 with the pushed-stack-arg pattern — the path we now reach is battle-tested production code.
- Encoder authority: `enc_blx(0x109F34, 0x3FB458) == f1f290ea` (round-trips the deployed bytes) and `enc_blx(0x2CDC, 0x3FAB68) == f7f344ef` (round-trips an independent live site) — checker g26.

### 1.5 STOP RULE — NOT TRIGGERED

The decode shows (a) three safely-usable empty slots (para0/1/2, hard-zeroed only by the type-3 branch choice) and (b) a contract that CAN carry both datums with a 4B in-window edit. Analysis-only DONE not required.

---

## 2. T2 — THE DELTA (r232 = r228 + join-carry)

**Patch spec (byte-exact):**
| field | value |
|---|---|
| window | VA 0x109F34..0x109F38 = img 0x109F74..0x109F78 (fail-join block interior) |
| old | `f1 f2 90 ea` (blx 0x3FB458 line-veneer) |
| new | `f0 f2 18 ee` (blx 0x3FAB68 ext-veneer) |
| effective changed bytes | 3 (0x109F74 f1→f0, 0x109F76 90→18, 0x109F77 ea→ee; 0x109F75 written-unchanged) |

Laws held:
- **ZERO new cave window** — no bytes added anywhere; the 4B write sits inside the existing live fail-join block. 4-clause cave law N/A (no cave); boot path untouched: `custom_configmem` 36B @img 0x6A37D0 byte-identical to base AND to r219.elf, `INT_IntializeSystemMemory` dispatch chain (movw 0x51B23A / movt 0x51B23E / ldr 0x51B254 / blx r4 0x51B256) byte-identical (checker g20) — KAL keeps dispatching the REAL body every MD life.
- Keeps verbatim: H1, r222 cave payload + vector word 0x00030BED + pool, W1/W2/W3 + dead tail, the four 6B sites, DclSIM_Open/Configure, 6 wrapper sites (checker g21–g23, g30 global outside-window identity).
- Server: **READ-ONLY recon only** (connected; no r228-size file exists server-side — the r228 base exists only locally, as in phase-306/307; no tree writes, no builds, nothing to `.orig`-back up). Patch applied to the md5-verified local base.
- DB pairing UNCHANGED (`1ca5dce3` anchor; payload-only delta).
- Determinism: build script re-run → byte-identical r232 (checker g29 re-derives + double-run md5 equality logged).

**Verify chain (ALL green):** `00_md5s.txt` + byte-diff confined to the single declared window + `offline_check_phase308.py` **39/39 PASS rc=0** (one-shot; `logs/offline_check_phase308.out.txt`).

---

## 3. T3 — expected soak signature change

Per MD life (r228 cadence preserved, ~300s WDT pairs), the guard-fail line changes ONLY in its para values:
```
BEFORE (r228)                     AFTER (r232)
exception type(5):ASSERT          exception type(5):ASSERT
filename = dcl_sim.c              filename = dcl_sim.c
line = 740                        line = 740
para0 = 0, para1 = 0, para2 = 0   para0 = <failed guard word>, para1 = <handle>, para2 = <cmd>
ELM_status: de ... reset MD       ELM_status: de ... reset MD  (unchanged)
```
- para2 = cmd **names the failing wrapper** (8 ⇒ sim_initialization→queryspeed→get_speed chain; 0/1/3/6/9 ⇒ NULL-ctx message-handler path — phase-305/306 prediction).
- para1 = handle classifies the corruption class (small VA ⇒ NULL+K image-byte sub-path; 0xF295B8xx ⇒ simResource record corrupted after a real DclSIM_Open; other BSS ⇒ ctx corruption).
- para0 additionally discriminates the failing ROUTE (head vs tail) and shows the raw corrupt word itself.
- Type tag stays 5 unless para0 == the pool sentinel AND all three paras are equal — with real datums this is not expected; even then the frame family is identical (still ASSERT).
- Behavior/terminality unchanged: the assert path is the same `assert_common` tail that r228 runs every cycle; the MD still asserts and resets after WDT. **This is a capture, not a fix** — SIM NOT_READY is expected to persist until the upstream RCA (named by the capture) is fixed.

## 4. Rollback

- Device-side one-swap: `/sdcard/r228_staging.img` md5 `06997396…` (re-verify pre-restore) + DB `1ca5dce3`; r219b `f85ff9a5` + DB as the deeper anchor; r226 `de22ce71` /sdcard.
- r232 is payload-only: reverting = re-flash r228; no DB change either way.
- In-image rollback is trivial by construction: restore the 4B window to `f1f290ea` (= r228 exactly).

## 5. Evidence index (modem-ver-233/)

| artifact | content |
|---|---|
| scripts/t1a_join_and_veneer_decode.py + logs | DclSIM_Control full decode, veneer symbol table, pool strings, r228==ELF identity |
| scripts/t1b_veneer_contract_decode.py + logs | PT_LOAD map, ARM-veneer discovery, off-by-one lesson, odd-entry decodes |
| scripts/t1c_even_entry_and_paraprint.py + logs | even-entry chain decode, para publish tail, assert_common wiring, format-string sweep |
| scripts/t1d_ext_veneer_and_patch_bytes.py + logs | ext veneers, calibrated BLX encoder (round-trip proof), patch bytes, simulated join |
| scripts/t1e_census_and_verdict.py + logs | 13,022 line-veneer sites, ext liveness, T1 verdict |
| scripts/t2_build_r232.py + logs | deterministic build, diff table, patched-join decode from img bytes |
| offline_check_phase308.py + logs/out.txt | 39/39 gates (md5s, window confinement, raw fields, decodes, keeps, boot path, liveness, determinism, global identity) |
| logs/00_md5s.txt | md5 table (self-line excluded per honesty law) |

## 6. In-phase honesty notes

- First veneer decode attempt produced empty/garbage output: the 8B veneer is **ARM-mode** (`ldr pc,[pc,#-4]`), and symtab st_values carry the Thumb bit — even-entry re-decode fixed both (logged in t1b).
- First BL/BLX census scanner returned 0 sites (hand-formula sign/shift bug + wrong hw2 read); replaced with a **calibrated encoder** validated by round-tripping two independent deployed byte sequences before reuse (t1e).
- t2 build assert initially expected exactly 4 changed bytes; the honest delta is 3 changed of 4 written (byte 0x109F75 identical) — assert relaxed to window-subset, count reported verbatim (r230 precedent of written-unchanged bytes).
- para slot count phrasing: the print exposes 3 paras (0/1/2) + a 4th stored slot (g+0x1C, not in the EX summary line) + the flag byte; "5 print para slots" mapped = para0/1/2 (printed) + para3 (stored, unprinted) + site-global (LR) — all decoder-pinned in t1c.
