# REPORT-r211j — scheduler third-source instrumentation (binary-cave hook)
2026-11-03 — follows REPORT-r211i.md. Per INBOX 13:34 (decision key row 3).

## What r211i proved (falsification sealed)

- fsd logcat from the r211i boot PROVES the _003 regen executed: EL30_003 +
  EL6C/EL6D_003 (302 B) + EL6E/EL6F_003 (74 B) + the full EL5x/EL6x_003 set
  were read (Temp/r211i_fsd_logcat.txt).
- The r211i EVENT validation hook compiled (ELF: nvram_external_read_data
  grew 0xB8 → 0x120, both guards present) yet the walked row STILL hits
  EPHY_ErrorCheck_TRx_Event_Type with (0,1,3).
⇒ The type-3 row reaches the scheduler from NEITHER lte_custom_mipi.c
  statics (r211g/h falsified) NOR the NVRAM _003 records (r211i falsified):
  a THIRD source writes the runtime EVENT table that
  mipi_sch_trx_subband_evt_data_configure_process @0x1eb1d4 walks.

## r211j = instrument, no guessing

Binary-cave hook (r206c method) on r211i.img. Payload offset = VA + 0x40
(verified by the bl-pair pattern: exactly one bl-to-wrapper site at payload
0x1eb464, whose bl target decodes to wrapper payload 0x1ec570 = VA 0x1ec530).

Two patched regions only:
1. **Hook** @VA 0x1eb424 (payload 0x1eb464): the original
   `bl EPHY_ErrorCheck_TRx_Event_Type` (01 f0 84 f8) → `bl #0x1e9680`
   (fe f7 2c f9) — into the cave.
2. **Cave** @VA 0x1e9680 (payload 0x1e96c0, 12 B inside the dead
   META/ATE-only handler EPHY_TEST_CMD_SET_HANDLE @0x1e966c, size 0xA4,
   never invoked on a normal boot):
   ```
   push {r4, lr}        ; r4 = row pointer, lr = 0x1eb429
   mov  r0, r4          ; code = row ptr
   movs r1, #0          ; info = 0
   bl  kal_fatal_error_handler_int (0x37ca50)
   pop  {r4, pc}        ; dead fallback: kal_fatal is terminal (never returns)
   ```
   kal_fatal_error_handler_int's prologue (38 b5 04 46 0d 46 7e f0) verified
   intact. Because kal_fatal is terminal (tail-calls fatal_error_handler →
   reset), the assert wrapper NEVER executes — so if the modem proceeds
   past this point, the assert loop is ALSO bypassed and boot may continue.

## Encodings

Produced by keystone (KS_ARCH_ARM/THUMB, addr-annotated) and validated by
capstone round-trip disassembly + a self-test of the hand-BL encoder against
the ELF's own bytes. All hand BL/B.W encoders were discarded after
discovery that the build's B.W uses a non-standard J2 position (bit11=0 for
a backward branch with imm11[10:9]="10") — keystone matches the ELF pairs
(b.w fff756bd → 0x30890 etc.); hand encoders do not.

## Verification (verify_r211j.py — ALL PASS)

- r211j.md5 = f0530a179fd8a4745ae24b8351e8bd7a, size 9,000,996 (same as
  r211i).
- Diff vs r211i = exactly 2 regions: [0x1e96c0,0x1e96cc) cave + [0x1eb464,
  0x1eb468) hook. Vector pool 0x20–0x40 byte-identical. kal_fatal prologue
  untouched.
- capstone: hook decodes `bl #0x1e9680`; cave decodes
  push/mov/movs/bl(0x37ca50)/pop — exact sequence above.
- Encoders (keystone) reproduce the ELF's own bl pair (01 f0 84 f8) at
  0x1eb424 → 0x1ec530 and the b.w pair (ff f7 56 bd) at 0x30de0 → 0x30890.
- Companion deliverable: make_r211j.py (the patcher, doubles as
  documentation), verify_r211j.py (independent checker).

## Interpretation key for the soak (Hermes)

The FIRST assert-cycle prints one line per cycle via the existing CCCI fatal
path: `code 2 = <DECIMAL>` (r206c-proven format; same channel as the r20x
"code 2 = 3661119" lines). Decode:
- `rowptr = <DECIMAL>` → hex(rowptr):
  - inside 0xF27xxxxx / 0xF2xxxxxx (CACHED_EXTSRAM statics region) → the
    scheduler walks OUR static tables after all → the check consumes a
    DIFFERENT stride/offset than assumed (dump row comparison next round).
  - inside 0xF39xxxxx (CACHED_EXTSRAM_NVRAM_LTABLE / .bss) → the scheduler
    walks zero-init scratch → the type-3 row was WRITTEN there by another
    module; identify the writer by symbol-map neighborhood.
  - inside 0x7003xxxx / 0x7004xxxx (QUC/EMI shared region) → third source =
    a preloaded EMI blob; locate the copying module.
  - elsewhere → hex the value and match against the .sym map (region owners
    sorted by address are in REPORT-r211g.md's wrapper roster section).
- Onset: the hook replaces the FIRST assert with a fatal-report + CONTINUE.
  Expect the dmesg "code 2 =" line at the PREVIOUS line-135 onset time
  (~82–106 s), possibly REPEATING per scheduler pass (no assert loop — the
  modem keeps running past it). If the modem then boots to radio-up, this
  is simultaneously the S1 signal measurement chance.
- If NO "code 2 =" line appears at all and the modem boots clean → the
  check site 0x1eb424 was never reached this boot (scheduler path gated);
  report and re-hook the wrapper 0x1ec530 entry instead.

## Flash decision key (Hermes)

FLASH r211j.img + r211i DB (paired — the DB is unchanged from r211i; pair
6eb84c3e228a930b8ecd3cfd6c75c1f8), TWRP rm+fresh dd.
Rollback anchor: .pre = r206b cbddd922 + stock DB 5353d505 (TWRP dd writes
straight over r211i).
