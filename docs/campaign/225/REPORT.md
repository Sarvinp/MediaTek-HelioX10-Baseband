# REPORT — phase-300-r225-nullbuf-caller-capture (analysis-only, modem-ver-225)

Claim: `CLAIMED_phase300.txt` (2026-11-09 04:11 UTC, opencode). Task: INBOX 2026-11-08 20:5x,
T1(a) invocation/registration census + blob-xref map + r4-ownership proof; T1(b) options card.
Base analysis artifact: `modem-ver-219/r219.elf` md5 `27e6aa3a3618f75cf66c61eebd9a0e8e`
(verified on disk this phase). LAWS HELD: zero device contact, server READ-ONLY (2 greps only),
no builds, every claim cites real tool output.

## T1(a-1) The "2 foreign blob xrefs" are DISPROVEN AS XREFS — they are `.symtab` metadata

ELF layout probe (`scripts/t1_phase300_evidence.py`, log `logs/t1_phase300_evidence.out.txt`;
independent re-check `offline_check_phase300.py` 30 PASS / 0 FAIL rc=0, log
`logs/offline_check_phase300.out.txt`):

| file offset | containing section | section range | record | value |
|---|---|---|---|---|
| 0xBA08B4 | **`.symtab`** (SHT_SYMTAB, off 0xa7e810..0xcbd450, NOT loadable) | delta 0x1220a4, idx 74250 | `$t` (local NOTYPE Thumb-mode marker) | st_value = **0x4E2278** (even) |
| 0xC9BB44 | **`.symtab`** | delta 0x21d334, idx 138547 | `sim_read_service_table` GLOBAL FUNC | st_value = **0x4E2279** st_size = **0x168** (odd, Thumb) |

Both hits sit at symtab-entry offset +4 = the **st_value field** of the function's own two
symbol records (INBOX "even"/"odd" = the even/odd ADDRESS values 0x4E2278/0x4E2279, not file
parity). Independent whole-file u32 census re-run: exactly 2 hits for 0x4E2278 and exactly 2
for 0x4E2279... precisely 1+1 = 2 total, both inside `.symtab`, **zero in any loadable section**
(checker C1/C2/C2b). Consequence: the census conclusion is STRONGER than INBOX assumed — the
function address exists nowhere in the image except its own symbol metadata.

## T1(a-2) Invocation mechanism census — every static form = ZERO; dispatch is runtime-computed

Census (all zero across the 7 file-backed loadable regions PT1 ROM / PT3 INTSRAM_CODE /
PT4 EXTSRAM / CACHED_EXTSRAM / NVRAM_LTABLE / DSP_TX / DSP_RX):
- BL/BLX/B.W into 0x4E2278/79 — ZERO (Hermes census, INBOX 20:5x).
- u32 literal == 0x4E2278/79 — ZERO in loadable memory (Hermes + this phase's independent scan).
- **movw/movt pointer synthesis** (Thumb 0xF240/0xF2C0 pairs both orders + ARM 0x30/0x34 pairs
  both orders) — ZERO (`scripts/t1_phase300_evidence.py` section 3; checker C3). This form is
  invisible to a u32 scan; now ruled out.
- **Jump-table delta form** (table_va + u32(table_va) == target) — ZERO (checker C3b).
- Residual: PC-relative synthesis (adr/add class) inside **closed** objects — not enumerable.

Mechanism decoded instead (`sim_task_main` @0x4DF8D9, GNU objdump + capstone, checker C5):
```
0x4df8da ldr r5, [pc, #0x64]      ; literal @0x4DF940 = 0xF37684A0 = sim_context_g (STT_OBJECT 0x14E0)
0x4df8de mov.w r4, #0xa70         ; record stride = 0xA70
0x4df900 ldrh.w r1, [sp, #2]      ; msg->msg_id
0x4df904 sub.w r3, r1, #0x66      ; idx = id - 0x66
0x4df912 mla  r3, r4, r3, r5      ; record = sim_context_g + (msg_id - 0x66) * 0xA70
```
The SIM task dispatches by **msg-id-indexed records inside `sim_context_g` itself**; handler
binding is runtime data, which is why the whole reader family has zero static xrefs. Module
registration block `sim_handler_info.20694` @VA 0x733548 = {**sim_task_main** 0x4DF8D9,
**sim_process_init** 0x4DF8A1, 0} (checker C5) — task-info-block dispatch; even
`sim_initialization` @0x4E3E45 has ZERO static callers. Sibling symmetry:
`usim_read_service_table` @0x4F0309 also has ZERO static BL/BLX and ZERO literals (checker C7);
our own r41 capture precedent (`tools/htc/round41/r41.md`) proved its runtime caller by LR =
`usim_initialization+0x2B8` — the same capture class option B now applies on the SIM side.

## T1(a-3) Tree grep — declaration, definition source, and the decisive signature

`logs/t1_tree_grep.out.txt` (server READ-ONLY greps on
`/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24`):
- `modem/sim/include/sim_private_api.h:720`:
  **`extern sim_cmd_result_enum sim_read_service_table(sim_context_struct *this_sim);`**
  → the faulting r0/r4 is the **SIM CONTEXT POINTER**, not an arbitrary buffer.
- `sim_trc.h:575`: TRC_MSG(GROUP2_SIM_READ_SERVICE_TABLE, "sim_read_service_table()") — the
  function traces its own name on entry (MD-side trace, not visible in kernel dmesg).
- Definition: **`libsim.a(sim_handler.obj)`** per build map (both LCSH and HIAU flavors) =
  **CLOSED prebuilt library**; ZERO `.c` definitions anywhere in the tree. Our build lineage
  confirmed: `build/MT6795_HIAU/LWG_DSDS_CUSTOM/...sym: 004e2278 g F ROM 00000168
  sim_read_service_table` — exact r219.elf address.
- Caller-boundary consequence: since no open-tree caller exists (zero static xrefs), the
  indirect caller lives in closed libsim code → **static naming from our side is impossible**;
  only a runtime LR capture can name it.

## T1(b) r4 ownership proof — r4 ≡ this_sim, and dst=0x15 ⟹ this_sim == NULL

Full-body decode of `sim_read_service_table` [0x4E2278, +0x168) — GNU
`arm-none-eabi-objdump` (`logs/t1_objdump_blx.out.txt`, authority; capstone 5.0.7 used for the
wide-window disasm but skips F718/E89x branch pairs — documented decode-notes in scripts) + capstone stream (`logs/t1_phase300_evidence.out.txt`):

- `0x4E2280 mov r4, r0` — **the only destination-write of r4 in the pre-fault window
  [0x4E2280, 0x4E22A6)** (checker C4, GNU-verified; ldm/pop excluded by semantics).
- `0x4E228C add.w r7, r4, #0x15` (GNU prints #21 decimal = 0x15).
- `0x4E22A4 mov r0, r7` ; `0x4E22A0 movs r2, #0x11` ; `0x4E22A2 mov r1, #0` via r5=0 chain;
  **`0x4E22A6 f718 e894 blx 0x3fa3d0`** (GNU-verified; bytes `18 f7 94 e8`).
  → call = memset-family(r7 = r4+0x15, 0, 0x11). 0x11 = 17 B = the 3GPP TS 51.011 SST max
  length; the function zeroes the SIM-Service-Table cache at ctx+0x15..+0x25, then reads
  `[r4,#0x15..#0x23]` into trace logs (line args 0x1C16/0x1C39) — the reader is the EF 6F38
  SST reader, matching its name and the 0xA00 status compares.
- First memset in the function @`0x4E2288` (also blx 0x3fa3d0) is `memset(sp+8, 0, 0x16)` =
  stack scratch — non-faulting; the faulting one is the SECOND @0x4E22A6.
- Veneer chain re-verified end-to-end: blx → 0x3FA3D0 = `ldr pc,[pc,#-4]` (e51ff004), literal
  @0x3FA3D4 = **0x70038F48** = `__wrap_memset` PT3 entry (checker C4).
- Arithmetic: measured fault dst = 0x15 (r224 code1=21, invariant) = r4 + 0x15 ⟹ **r4 = 0 ⟹
  the caller passed this_sim = NULL** (checker C4 NULL-math). r224 code2 = 5120683 = 0x4E22AB
  = 0x4E22A6+4+1 = return VA after the faulting blx (checker C4).

With the header signature: **the fault is `sim_read_service_table(NULL)` — a NULL SIM context
handed to the reader by an indirect (runtime-dispatched) caller in closed libsim code.** Note
`sim_context_g` = 0xF37684A0 ≫ 0x1000 is the healthy value (phase-245/260 seeded data there);
NULL means an unbound/empty slot binding, DSDS-context class.

## OPTIONS CARD (T1(b)) — Hermes adjudicates; opencode builds ONLY the card winner

### Option A — extend r224 wrapper to derive+capture r4 = r0−0x15 into code2 (or second datum)
- Info value: **≈ ZERO.** r4==0 is already arithmetic-certain (single-def proof above); code2
  already carries LR→0x4E22AB which NAMED the faulting site. The indirect caller's identity is
  NOT present in any register at fault time (fault-time LR is inside the reader).
- Risk: low (extends the proven-dead region; 36 B spare to 0x30C64 per INBOX), but it consumes
  the remaining spare for no identity datum.
- opencode rank: **NO.**

### Option B — entry-guard on `sim_read_service_table` @0x4E2279 (fires only r0 < 0x1000)
- Semantics: at ENTRY capture code1 = r0 (= this_sim; expect 0) and code2 = **task LR =
  return address of the INDIRECT caller** → symtab names the one-level-up caller. Decisive
  datum for the open question.
- False-positive class: **ZERO** — any this_sim < 0x1000 would already fault at the same
  memset (r219b/r222/r224 soak history shows exactly this fault recurring every WDT cycle);
  healthy ctx = 0xF37684A0 ≫ 0x1000. Same no-false-positive law as the r224 dst<0x1000 class.
- Mechanism fit: dispatch is runtime-computed (msg-id table) — a head-entry guard catches EVERY
  invocation path, unlike any call-site patch.
- Engineering constraints (resolve at build-dispatch, not blockers):
  1. Head patch 8 B at 0x4E2278 (r224 W1 8-byte-head-trampoline precedent class, accepted).
  2. Cave space: 36 B spare in 0x30BEC..0x30C64 is likely too tight for guard+displaced+return
     (~40–48 B) → compact encoding, OR a NEW dead region with fresh deadness proof (zero-xref
     census), OR re-load displaced insns after capture. NEVER spill — 0x30D10.. is LIVE
     (UL1D_MIPI_MetaBsiDebug, r220 stop-check). r224 capture redirect + wrapper stay VERBATIM
     (the r224 guard remains the fault detector; B adds an EARLIER capture point; the two fires
     are distinguishable by code1: 21 vs 0).
- Expected soak read (document for Hermes): type(6) with **code1 = 0** (NULL this_sim) and
  **code2 = Thumb VA inside closed libsim code** (symtab still names the containing function —
  objects carry symbols). Sibling precedent: r41 measured LR = usim_initialization+0x2B8 on the
  USIM side; the SIM-side analog plausibly lands in sim_initialization/sim_task_main family —
  but B MEASURES it, no prediction is trusted.
- Risk line: head patch on a LIVE function entry — same patch class as r224 W1 (accepted and
  soak-proven); revert = one-swap to r224 c396cd05 (staged /sdcard) or r222 0bd92905.
- opencode rank: **YES — recommended** (the only option that names the indirect caller).

### Option C — zero-flash static completion (opencode's option; sub-tracks already executed)
- C1 (DONE, exhausted): mechanism named (msg-id-indexed dispatch through sim_context_g records;
  libsim.a closed); static caller naming PROVEN IMPOSSIBLE from the image alone (all four
  representable forms censused zero). C1 cannot go further.
- C2 (DONE, negative): pulls-299 kernel-side soak dumps carry ZERO MD-side SIM trace lines —
  trace-mining existing captures yields nothing (`logs/offline_check_phase300.out.txt` C6).
- C3 (available, cheap, no flash): decode sim_context_g record layout (stride 0xA70, field
  +0x56E, the +0x15 17-byte SST cache) to PREDICT which msg-id drives the read — interpretation
  aid for B's code2, cannot name the caller alone.
- opencode rank: **adjunct/fallback** — C3-only is a valid zero-flash cycle if Hermes prefers;
  it does NOT replace B for naming.

**Recommendation: adjudicate B.** On a B win, r225 build round = make_r225.py + verify_r225.py
per build-round law on the r224 base c396cd05, cave/region decision resolved with a fresh
deadness census before any byte is written.

## Honesty notes (in-phase draft states)
1. Draft u32-census phrasing "1+1=2 hits" conflated per-value counts; exact statement: exactly
   ONE hit for 0x4E2278 (file 0xBA08B4) and ONE for 0x4E2279 (file 0xC9BB44), both .symtab.
2. Capstone 5.0.7 skips the F718/E89x branch pairs (both blx sites) — decode authority for the
   faulting window switched to GNU arm-none-eabi-objdump 4.6 (`logs/t1_objdump_blx.out.txt`);
   capstone retained for the wide-window symbol annotation only.
3. First dispatch-table-base literal read used a non-aligned PC formula (0x352AF376 nonsense);
   corrected to align4(0x4DF8DA+4)+0x64 = 0x4DF940 → 0xF37684A0 (sim_context_g). Correction
   logged in `logs/t1_phase300_evidence.out.txt`.
4. First offline-checker run 23/4 FAILs were CHECKER bugs (NOBITS file-range overlap, ldm
   base-register false-positive, capstone skip quirk, NOBITS/type compares) — all fixed with
   the final 30/0 run; intermediate transcripts retained (logs/offline_check_phase300.*.out.txt).

## Deliverables
- `CLAIMED_phase300.txt`, `scripts/t1_phase300_evidence.py`, `scripts/t1_tree_grep transcript`
  (`logs/t1_tree_grep.out.txt`), `logs/t1_phase300_evidence.out.txt`,
  `logs/t1_objdump_blx.out.txt`, `offline_check_phase300.py` (rc=0, 30/0),
  `logs/offline_check_phase300.out.txt`, `index.json`, `logs/00_md5s.txt`, this REPORT.md.
- No img built (analysis-only DONE per INBOX; no build before Hermes adjudicates the card).
- Phone untouched; server untouched (2 READ-ONLY greps). Rollback anchors intact:
  r219b f85ff9a5 + DB 1ca5dce3; r222 0bd92905; r224 c396cd05 ON DEVICE + /sdcard staging.
