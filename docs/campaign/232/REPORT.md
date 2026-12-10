# phase-307-r231-capture-causality — REPORT.md

Folder: D:/htc-modem/modem-ver-232/ (claimed CLAIMED_phase307.txt)
Dispatch: INBOX top 2026-11-09 02:4x (Hermes verdict phase-306/r230 = FLASHED, CAPTURE-REGRESSION, FAIL-BOOT, rolled back to r228).
Nature: ANALYSIS-FIRST phase — **no img built** (analysis-only DONE per phase-296 precedent; Hermes adjudicates next build).
Base gates re-hashed at claim: r219.elf `27e6aa3a3618f75cf66c61eebd9a0e8e`, r228.img `06997396b24e8e1f487491132718d51e` (both EXACT vs dispatch).
LAWS HELD: zero device contact (phone r228 06997396 + DB 1ca5dce3, Hermes-owned); server UNTOUCHED this round (all work local; r219.elf/r228.img/r230.img/soak-r230 local copies); modem-ver-231 read-only (r230.img re-hashed `4f52f0ec9d2f9ca43b33bca343b90a16`, never written); every claim cites real tool output (scripts/ + logs/ in this folder).

---

## HEADLINE (T1 answered completely)

**The custom_configmem dispatcher is `INT_IntializeSystemMemory` @VA 0x0051B21C (size 0xE8).**
It builds the function pointer **in registers by movw/movt split-constant** — `movw r3,#0x3791` @0x51B23A (bytes `43f29173`) + `movt r3,#0x6a` @0x51B23E (bytes `cff22633`... deployed `c0f26a03`) = **0x006A3791 = custom_configmem|1** — stores it to `[r7,#0x14]`, loads it into **r4** (`ldr r4,[r7,#0x14]` @0x51B254, bytes `7c69`), and dispatches **`blx r4`** @0x51B256 (bytes `a047`). This is a bit-exact match for the r230 fault signature: `code1 = 6961041 = 0x6A3791` = the dispatch register itself, published by the stub's first instruction (`movs r0,r4`). The dispatch return address is **LR = 0x51B259** (blx sets Thumb LR to next insn|1).

This address form is invisible to every prior census class: the constant is **split across two 16-bit immediates**, so it appears neither as a u32 data word NOR as a literal-pool word. The split-constant census run this phase across ALL 7 file-backed PT_LOAD regions (3,242,766 instructions decoded) finds **exactly ONE pair image-wide** — this one. The dispatcher naming is exhaustive, not a sample.

## T1 — Deliverables of the hunt

### T1a REVERSED census (mandated): VA-as-DATA scan — ZERO hits
`scripts/t1a_reversed_census.py` → `logs/t1a_reversed_census.out.txt`
- Scanned u32 LE byte-patterns (via `bytes.find`, so unaligned occurrences included) for **0x006A3790 / 0x006A3791 / 0x006A378F / 0x006A3798** across:
  - r219.elf ALL 8 file-backed PT_LOAD regions (13 phdrs; ROM 0..0x7506F8, INTSRAM 0x70000000+0x42424, EXTSRAM 0xA00000+0xA0200, CACHED_EXTSRAM 0xF276D000+0x4610C, NVRAM_LTABLE, DSP_TX/RX): **0 hits**.
  - r228.img payload (offset==VA, 9000972B): **0 hits**; SSSS hdr64 + trailer236: **0 hits**.
- Corollary: the phase-306 "0 literal words image-wide" claim was CORRECT — and insufficient. The value genuinely never appears as data; the miss class is the **computed (movw/movt) constant**, not a missed table.
- ELF relocation check (`scripts/t1c_dispatch_hunt.py`): **NO REL/RELA sections exist in r219.elf at all** → zero link-time relocation surface. The dispatch address is constructed at runtime, in code.

### T1b The REAL custom_configmem body — decoded (this is the functionality r230 destroyed)
`scripts/t1b_body_decode.py` → `logs/t1b_body_decode.out.txt`
- ELF symbol: `custom_configmem` **VA 0x6A3791, size 0x24 (36B)** — 20B code + 4-word literal pool, residing in section `ROM` (shndx 1). The INBOX 24B (`10b5044c...43c1900`) = first 24B **verified byte-exact** in deployed r228.img @img 0x6A37D0 and in r219.elf @VA 0x6A3790 (r228 payload == ELF bytes, True).
- Capstone Thumb decode (logs/t1b line 538-552):
```
0x6A3790 push {r4, lr}
0x6A3792 ldr  r4, [pc,#0x10]   ; pool 0x6A37A4 = 0x00193CC4
0x6A3794 str  r4, [r0]         ; *out_sys_total  = 0x193CC4 (1,650,628 B)
0x6A3796 ldr  r0, [pc,#0x10]   ; pool 0x6A37A8 = 0xF37F87F0
0x6A3798 str  r0, [r1]         ; *out_sys_ptr    = System_Mem_Pool
0x6A379A ldr  r1, [pc,#0x10]   ; pool 0x6A37AC = 0xF37C7384
0x6A379C str  r1, [r3]         ; *out_dbg_ptr    = Debug_Mem_Pool
0x6A379E ldr  r3, [pc,#0x10]   ; pool 0x6A37B0 = 0x0003146C
0x6A37A0 str  r3, [r2]         ; *out_dbg_total  = 0x3146C (202,092 B)
0x6A37A2 pop  {r4, pc}
```
- Semantics (consumer wiring proven in `logs/t1c4_dispatcher_named.out.txt` + symbol table): `INT_IntializeSystemMemory` calls it with **four stack-slot pointers** and publishes the results into named globals:
  - `sys_mem_ptr` (0xF326DB9C) ← **System_Mem_Pool** (0xF37F87F0)
  - `sys_mem_total_size` (0xF326DB90) / `sys_mem_left_size` (0xF326DBA0) ← 0x193CC4
  - `debug_mem_ptr` (0xF326DBA8) ← **Debug_Mem_Pool** (0xF37C7384)
  - `debug_mem_total_size` (0xF326DBB4) / `debug_mem_left_size` (0xF326DBA4) ← 0x3146C
  - plus constants: `intram_mem_ptr`/`intram_stack_min_addr` (0xF326DBB0/DBC4) ← 0x700530E0 (INTSRAM), `intram_mem_left_size` (0xF326DB8C) ← `internal_ram_pool_size_g` (0xF2781864), `intram_stack_max_addr` (0xF278182C) ← size+0x700530E0.
- **Verdict: custom_configmem is the SYSTEM/DEBUG MEMORY POOL DECLARATION consumed by KAL init.** It is a pure 4-slot output initializer — harmless in place, and **required for boot**.

### T1c The dispatcher + full boot chain (named, every link cited)
`scripts/t1c4_dispatcher_named.py` → `logs/t1c4_dispatcher_named.out.txt`; `scripts/t1c5_bootchain_allregions.py` → `logs/t1c5_bootchain_allregions.out.txt`; `scripts/t1c6_kal_init_chain.py` → `logs/t1c6_kal_init_chain.out.txt`
```
Application_Initialize+0xAE (bl @VA 0x0000343A)
  -> kal_initialize_mem            (VA 0x0037E994, sz 0x12; sole caller of the next)
     -> systemInitializeMemory     (VA 0x0051B304, sz 0x24; calls SSS_Init_Crypto_Drv first)
        -> INT_IntializeSystemMemory (VA 0x0051B21C, sz 0xE8)
           movw r3,#0x3791 / movt r3,#0x6a   ; the ONLY construction of 0x6A3791 in the image
           str r3,[r7,#0x14]; r0..r3 = 4 stack slots; ldr r4,[r7,#0x14]
           blx r4                            ; -> custom_configmem(0x6A3790)  LR=0x51B259
```
- `INT_Initialize` (0x2A88, the reset entry, 0 inbound BL edges) runs cp15/cache/MPU/EMI init, then Application_Initialize runs — the dispatch executes at the **earliest KAL boot of EVERY MD life** (in stock HTC img too — this is core system init, not campaign-specific).
- Split-constant census (`logs/t1c5`): PT_LOAD[1] 3,052,403 insns → 1 movw-half hit + 1 movt-0x6A hit = the one pair; INTSRAM_CODE 106,500 / EXTSRAM 307,613 / CACHED_EXTSRAM 135,263 / NVRAM_LTABLE 6,470 / DSP_TX 13,608 / DSP_RX 38,272 insns → **0/0/0**. TOTAL pairs = 1. Also **zero** `movw #0x3790/#0x3798` anywhere.
- Sim-chain exclusion (mandated "(c) upstream of DclSIM_Open/sim_al_reset"): `sim_al_reset` (VA 0x4F46D0 sz 0x604) contains **ZERO register-indirect call sites**; `DclSIM_Open` (0x109DC9 sz 0x84) zero; `DclSIM_Configure`/`DclSIM_Control` contain exactly one indirect site (`blx r3` @0x109F5A, the closed-lib internal dispatch, not our target). The mandated "blx-r4 site upstream of DclSIM_Open" does NOT exist in the sim chain — **the premise refines: the dispatch is upstream of ALL sim activity, in KAL memory init.**
- Sim chain ground truth banked anyway: `bl DclSIM_Open` @0x4F475C (bytes `15f434fb`, sim_id=0x1401) → handle → `str r0,[r4,#0x484]`; `bl DclSIM_Configure` @0x4F4808; `DclSIM_Control` 0x109EFC has exactly 6 wrapper callers (0x4F1C76 sim_driver_reset_api, 0x4F1C9E cmd_api, 0x4F1CB8 get_card_info_api, 0x4F1CD2 set_clk_stop_mode_api, 0x4F1D36 get_speed_api, 0x4F1DBE query_9000OnSelect_api); sim_al_reset has 9 inbound callers (sim_reset_req_handler+0x2A, sim_plug_in_ind_handler+0x34, sim_connect_with_phone+0x90, sim_start_req_handler+0x66, sim_recovery_timer_expiration+0x30, sim_read_imsi_req_handler+0x6E, sat_procomm_refresh+0x6CA, sat_reissue_refresh_handler+0xDC, usim_recovery_as_sim+0xE).

## T2 — Causality / verdict gate

### T2a WHY r228 is healthy (and what r230 destroyed)
- The dispatch runs **in every MD life of every image ever flashed** (including stock): `Application_Initialize → kal_initialize_mem → systemInitializeMemory → INT_IntializeSystemMemory → blx r4`. In r228 (and r219/r226/stock), the target is the **real 36B body**, which runs **harmlessly in place**: it fills the 4 output slots with {pool sizes, System_Mem_Pool, Debug_Mem_Pool} and returns. KAL init then has a valid memory layout and boots through to the DCL stage (r228 signature: type(5) dcl_sim.c:740 pairs ~300s cadence, MD reaches DCL).
- In r230 the SAME dispatch (bit-identical movw/movt, untouched) landed on the 24B **stub**. The stub never returns (kal_fatal is terminal — phase-303 law): the memory-pool declaration is never delivered, KAL init dies ~13s after image load, WDT resets, repeat. **MD never reaches sim init — which is exactly why r230 showed ZERO dcl_sim.c:740 asserts.**
- Fault-datums, all three lives (`logs/t2_dump_mine.out.txt`, from D:/htc-modem/soak-r230/d1.txt lines 535-541/1411-1415/2106-2110): code1=6961041=0x6A3791 at t=117.81/131.05/144.37 — the stub self-identifies via the aliased dispatch register r4 (stub `movs r0,r4`); code2=−226807522=0xF27B311E = **stale r5** (a .bss+0x12 pointer, deterministic every life) published by the stub's `movs r1,r5`; offender blank.
- **TIMING REFINEMENT (respectful correction of the 02:3x decode):** the death is NOT "at first sim_al_reset". The dispatch site is in `kal_initialize_mem` (KAL memory init), which runs ~13s after MD image load (image load ~104.7s per d1.txt line 16-26; first fatal 117.8s) — **before any sim task exists**. This is strictly consistent with all observed r230 properties (zero dcl_sim.c:740, baseband EMPTY, ~13.2s cadence = WDT cycle of a dead-at-KAL-init MD) and explains them better than a sim-stage death.
- Banked EX dump mining (Option C, `scripts/t2_dump_mine.py`): CCCI1-DUMP frames 000-0F0 (64 words, MD VA 0x000-0x100, "Dump MD image memory") compared against payload: **0 mismatches vs r230 AND vs r228** — the vector pool (EX magic 0x2A89 @0x20, Undef/SWI/PAbt 0x5173B3/CF/F7, deployed DAbt redirect **0x00030BED** = r222 cave word INTACT @0x30) faithfully matches both deployed images. **Honest limitation: this dump section contains the vector pool only — NO CPU register file — so the dispatch return address is NOT reconstructible from the banked artifact; it stands on static evidence (blx r4 @0x51B256 → LR 0x51B259).**

### T2b NEW CAVE LAW (formalized; supersedes the phase-306 deadness law)
A VA window W (and any cave inside it) is **dead-for-caves** unless ALL of:
1. **Negative census (old law, retained):** zero inbound branch/edge references into W (5-class Thumb + PT3 ARM B/BL + TBB/TBH + capstone-authoritative CBZ), zero LDR-literal words into W, no symtab overlap with a live symbol.
2. **Positive-value census (mandated this phase):** u32 occurrences of **W, W|1, W−1** (and W+8 checked here for good measure) as DATA anywhere — **ALL loadable regions, unaligned included** — must be ZERO (fn-pointer tables live as data).
3. **Split-constant census (NEW — the proven miss class):** movw/movt immediate pairs building W, W|1, W−1 (low half in {W&0xFFFF, (W|1)&0xFFFF, (W−1)&0xFFFF}, high half matching) must be **ZERO across all loadable regions**. Proof of necessity: the only dispatch of custom_configmem is such a pair — every prior census class scored zero on it.
4. **Residual (U-299-1, honesty clause):** register-held fn pointers written into RAM tables at runtime by other computed code remain statically unprovable-absent. Any candidate therefore ships either a runtime-exercised proof or an explicit Hermes-accepted residual-risk note.
**Consequence:** custom_configmem @0x6A3790 (all 36B, symbol-adjacent) is **PERMANENTLY OFF-LIMITS as a cave** — boot-dispatched every life through a register-held, split-constant-built pointer. r230's regression was 100% the cave CHOICE; the r230 patch mechanics (redirect encode, verify chain, byte confinement) were correct per their declared law.

## T3 — OPTIONS CARD (ranked; analysis-only DONE valid)

| Rank | Option | What | Evidence status | Risk |
|------|--------|------|-----------------|------|
| **1** | **A′ — IN-PLACE join capture on r228 base** (phase-306 POST-VERDICT P1, now strengthened) | DclSIM_Control guard-fail join 0x109F2C: carry r4=handle / r5=cmd into the EXISTING assert-print parameter slots (the continuation already prints filename/line/type(5) with paras 0/0/0) — assert STILL fires with real datums | The join is FAIL-ONLY (bne @0x109F22 + fall-through @0x109F2A, phase-306 T1); r228 is the stable capture platform (type(5) every cycle); **zero cave → immune to the entire cave-risk class** (U-299-1, split-constant, tables); boot path untouched (dispatch keeps running the real body) | Lowest. Precondition: next phase must decode the print-channel arg slots server READ-ONLY (`blx 0x3FB458` @0x109F32 — the type(5) para plumbing) and STOP if the decode contradicts (~6-16B est.) |
| **2** | **B — no-build upstream RCA on r228** | Why ctx/sim_hd is bogus at first DclSIM_Control: r228 soaks + tree reading; statically predict first wrapper (cmd=8 get_speed via sim_initialization→queryspeed chain per phase-305/306) | Partially banked (phase-305 two-level causality: NULL-ctx body runs fake-IMSI memcpy @0x4E3A04 etc.); r228 soaks banked d1-d7; remaining unknown (which wrapper, which handle class) needs capture or deeper static walk | Zero flash; parallel-safe; but cannot fully answer without a capture datum |
| **3** | **A — NEW-WINDOW cave capture** | Only if a candidate passes the FULL new 4-clause law | NO candidate validated this phase (both phase-306 alternates already rejected; custom_configmem now proven live). Candidate hunt = a follow-up phase | Higher: residual U-299-1 clause can never reach zero; requires Hermes-accepted risk note |
| **4** | **C — deep r230 EX-dump mining** | Reconstruct dispatch return address | Executed this phase within artifact limits: banked frames = vector pool only, **no register file** → return address stands static (0x51B259). A future full EE/ELM register dump would add runtime LR/r4 confirmation | None (read-only); DONE to its limit |

**RECOMMENDATION:** Rank 1 (A′ in-place capture) if Hermes still wants the DCL-guard datum — it answers "which wrapper / what handle" with zero cave exposure and preserves the r228 boot signature. If adjudication prefers zero-flash, Rank 2 (B) continues analysis-only. Either way r228 06997396 + DB 1ca5dce3 stays on device (untouched by this phase).

## In-phase honesty log (catches retained per house law)
- Sweep-v1 (t1c dispatch hunt) linear-disasm broke at 171 insns and the edge filter missed `bl #0x…` (leading `#`) and `op_str.startswith('0x')` — fixed by resumable decode + `lstrip('#')` (t1c3).
- Naive movw byte-pattern scan produced false candidates (wrong halfword byte-order: imm8 precedes Rd/imm3 byte) — replaced by capstone-decoded immediate census (t1c3/t1c5).
- First `symtab` parse in t1c used 24B Elf64 stride on a 32-bit ELF → parse error; fixed to 16B stride (t1c honored `sh_entsize` in t1b, which is why it worked there).
- Banked dump does NOT contain a register file — the dispatch's "reconstruct the return address" option is only partially executable; stated explicitly rather than inferred.

## Evidence index (all real tool output, this folder)
- logs/t1a_reversed_census.out.txt — reversed census (0 hits, regions enumerated)
- logs/t1b_body_decode.out.txt — real body decode + region symtab + pool words
- logs/t1c_dispatch_hunt.out.txt — section table (no REL/RELA) + sim_al_reset/DclSIM_Open full disasm
- logs/t1c2_sweep_symbols.out.txt — symbol ids (kal_get_send_msg_module_id_total_number tail, sim_get_ToalInterfaceCount, sim_check_card_exist, DclSIM_Configure) + u32 custom-region histogram (2 benign hits)
- logs/t1c3_full_sweep.out.txt — 3.05M-insn sweep: edge targets, movw/movt census, 1,631 indirect sites, chain indirect counts
- logs/t1c4_dispatcher_named.out.txt — **dispatcher full disasm + literal pool + sole caller**
- logs/t1c5_bootchain_allregions.out.txt — systemInitializeMemory disasm + all-region split-constant census (TOTAL=1)
- logs/t1c6_kal_init_chain.out.txt — Application_Initialize+0xAE caller + INT_Initialize callee list
- logs/t2_dump_mine.out.txt — dump mining, code1/code2 decode, 64-word payload match, global naming
- scripts/ — the six analysis scripts above (re-runnable, deterministic)
