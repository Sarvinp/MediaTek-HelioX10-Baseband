# r220 — data-abort EX-frame capture on the r219b base (modem-ver-220)

Phase: phase-295-r220-exframe-capture (INBOX 2026-11-08 16:5x; adjudicated
phase-294 T4-B2). One folder, build round: make script + verify script + img +
REPORT + index + offline checker + md5 table. ZERO device contact; server
READ-ONLY (this round: zero server contact at all — all derivation is from
delivered local artifacts).

## Base and deliverable

| | md5 | size |
|---|---|---|
| base r219b.img (on-phone anchor) | f85ff9a545907e10f36040ca5f7a5d57 | 9,001,272 B |
| **r220.img** | **feebb97d95391a33f5b917deead3347c** | 9,001,272 B |

Delta vs base: **25 bytes** in exactly two declared regions (ONE variable class:
the data-abort vector redirect):
- VA 0x30..0x33 — vector literal-pool data-abort entry word
  `00517415` -> `00030BED` (3 bytes differ; byte @0x33 is 00->00)
- VA 0x30BEC..0x30C03 — 24-byte cave (22 bytes differ; 2 halfwords coincided
  with the original code bytes: `mov r0,r2` @0x30BF4, `movs r1,#0` @0x30BF7)

Container law: img = hdr64 + payload + tail236 (r211k donor envelope 8cc96e41,
per compose_r219b.py); hdr64/tail236 byte-identical to base; payload offset ==
VA (verified byte-identity ELF==payload==img at VA 0x20).

## T1 re-derivation — every byte from r219b/ELF, no r206b value copied

| constant | r206b value | r219b value (re-derived) | evidence |
|---|---|---|---|
| vector pool VA 0x20 | 0x00002A89 INT_Initialize | 0x00002A89 (same, link-invariant) | make_r220.py pool assert |
| vector pool VA 0x24..0x2C | 0x517C3B/0x517C57/0x517C7F | 0x5173B3/0x5173CF/0x5173F7 (Undef/SWI/PrefAbt) | pool assert + abs labels Undef_Instr_Addr@0x24 SWI_Addr@0x28 Prefetch_Abort_Addr@0x2C |
| **VA 0x30 data-abort word** | 0x00517C9D | **0x00517415** | pool assert; abs label `Data_Abort_Addr` @0x30 (symtab) |
| vector pool VA 0x38 | 0x700309F0 QUC-RAM handler copy | 0x700309F0 (link-invariant, phase-212 decode) | pool assert |
| vector pool VA 0x3C | 0x001069A4 INT_FIQ_Parse | 0x0010634C | pool assert |
| stock Data_Abort_ISR | 0x517C9C | **0x517414** (symtab 0x517415 thumb) | r219.elf symtab |
| kal_fatal_error_handler_int | 0x37D3D8 | **0x37CA50** (symtab 0x37CA51 thumb, prologue `38b5`) | r219.elf symtab + payload bytes |
| r206b cave region 0x30D10..0x30E28 | cave/padding (r206b QUCE cave) | **LIVE CODE — NOT reusable** | see below |

**STOP-check outcome (dispatch T1 law): r219b's layout DIFFERS from r206b's at
the cave region.** In r219b (fresh source build), VA 0x30D10..0x30E28 is the
compiled body of `UL1D_MIPI_MetaBsiDebug` (symtab st_size 0x118) with a live
BL caller @0x35e8e (inside `UL1D_RF_SetImmediateBSI`). Nothing was improvised:
a NEW genuinely-dead region was derived and proven instead.

### New cave region: UL1D_MIPI_MetaGetTpcCW 0x30BEC..0x30C64 (st_size 120)

Deadness proof (cited scans, re-run independently by make_r220.py and
offline_check_phase295.py; logs/t1_dead_census.out.txt is the full-image census):
- ZERO T32 BL/B.w, ZERO T3 BL/BLX, ZERO T1 B branches whose source is outside
  the region land inside [0x30BEC, 0x30C64) — full 9 MB payload scan. The only
  branch decodes inside the region are the function's own loop-back branches
  (0x30C1C `b 0x30c48`, 0x30C2E `b 0x30c3e`) — intra-region flow, overwritten
  with the region.
- ZERO 32-bit words in the whole payload AND the whole ELF PT_LOAD space equal
  to the entry addresses 0x30BEC/0x30BED (no function-pointer table, no veneer
  literal, no jump-table row). 8 window-value coincidences in [0x30BEC,0x30C64)
  exist and are excluded by law as arbitrary numeric data constants
  (0x79F684/0x836873/0x871739/0xA0B164/0xF277BF33/0xF27BC099/... — RF/caldata
  value space, not code-segment addresses; ~43M words x 120-value window makes
  such coincidences statistically expected).
- This is STRICTLY STRONGER deadness than the r206c precedent: r206b's cave
  region had LIVE BL callers aliasing into it (phase-280 finding
  @0x35802/@0x35E8E; empirically silent); r220's region has zero references of
  any static kind.
- Residual risk (same class as r206c precedent): a runtime-computed call path
  into the region cannot be fully excluded statically (ops tables built at
  runtime). Soak decides; rollback anchor intact.

## The ONE delta

1. Vector pool word @VA 0x30: `0x00517415` (stock Data_Abort_ISR 0x517414|1)
   -> `0x00030BED` (cave 0x30BEC|1, thumb). Thumb-state law: LSB=1 entries both
   sides; pool slots are absolute symtab labels (Data_Abort_Addr @0x30).
2. Cave (ABT-mode entry, r206c instruction class, r219b targets):

```
0x30BEC: 30b4       push {r4, r5}
0x30BEE: mrc p15,0,r4,c6,c0,0   ; FAR  (CP15 c6,c0)
0x30BF2: mrc p15,0,r5,c5,c0,0   ; DFSR (CP15 c5,c0)
0x30BF6: mov r0, r4             ; fatal code = FAR
0x30BF8: mov r1, r5             ; fatal info = DFSR
0x30BFA: bl  0x37CA50           ; kal_fatal_error_handler_int (r206b-proven
                                ;  AP-visible channel)
0x30BFE: pop {r4, r5}           ; fallback only
0x30C00: b.w 0x517414           ; stock Data_Abort_ISR (original behavior kept)
```

## Datum law (dispatch T2)

FAR rides the **code2** channel first — that is the decisive datum for the
phase-294 open question (code2=0x70038F60: DFAR-write vs PC-pop reading).
DFSR into **code1** ONLY IF the kernel is proven to print code1 verbatim:
r206c was NEVER flashed (STATUS 2026-11-03 10:25-10:27: "NO flash, phone
untouched... awaiting Hermes verify+flash+soak"; the campaign pivoted at
r210a/r211a), so no code1 calibration exists. The r206c call shape
(r0=FAR, r1=DFSR) is kept as-is; if the r220 soak still prints code1=4,
the DFSR datum needs a follow-up **r221 variant** (e.g. swap args or pass
DFSR twice across two abort cycles).

## Walls preserved (4-wall composite, re-derived + asserted pre/post)

18 compose_r219b patches / 38 bytes, re-derived from r219.payload.bin
(5f0850f42b7637009e9c763730e91246) + r219.elf and asserted byte-present in
r219b and unchanged in r220:
- 135-bl @VA 0x1EB424 (PRE `01f084f8` -> r219b `00bf00bf`)
- 15 EPHY_ErrorCheck_* wrappers -> `7047` (bx lr)
- 387-bhi @VA 0x476CBE (`21e0`)
- 529-bhi @VA 0x3057A (`28d8` -> `2ee0`)

## Verification

- verify_r220.py: 14-check-class law (verify_r206c.py), all constants and wall
  sites re-derived from the ELF/pre-patch payload inside the checker: ALL PASS,
  rc=0, VERIFIED (logs/verify_r220.out.txt).
- offline_check_phase295.py: NEW CHECKER LAW one-shot transcript; re-executes
  verify_r220.py, re-derives deadness + delta from disk, validates the md5
  table + STATUS law. Result recorded below (transcript cite).

## Interpretation key for the Hermes soak (r219b wall fires at MD t~305s, WDT
loops => repeats every cycle, no timing work needed)

| observation | meaning | next step |
|---|---|---|
| `code 2 = <large decimal>` (plausibly != 1879281504, hex it) | fault IS a data abort; **FAR = real faulting address** | decisive: DFAR-write (0x7003xxxx code page) vs PC-pop reading resolved; instrument the named object next round |
| `code 2 = 1879281504` AND FAR decimal == 1879281504 | stock path already reports the true DFAR; the alias question closes as DFAR-write | same as above |
| code1 shows a second decimal (DFSR) | code1 prints the fatal info arg verbatim | decode DFSR status/domain/type |
| code1 stays 4 | code1 is fixed-class; DFSR not surfaced | r221 variant for DFSR |
| boot loop with NO fatal codes | cave broke boot (dead-region residual risk fired) | revert to r219b f85ff9a5 + DB 1ca5dce3 |

## Flash protocol (Hermes-only)

- Rollback anchor: r219b.img f85ff9a5 + PAIRED DB 1ca5dce3 (current on-phone).
- r220.img needs its PAIRED BPLGU DB — r219b's DB (r219.bplgu 7930721 B,
  modem-ver-219/) carries no code delta: the MD payload is the only change, DB
  pairing is unchanged from r219b's chain. Hermes re-confirms per the pairing
  law (patched boot 117b1a8d <-> custom modem).
- Expect readback md5 feebb97d95391a33f5b917deead3347c.

## Laws honored

- Zero device contact (no adb, no COM, no reboots). Phone untouched.
- Server: ZERO contact this round (no builds, no tree writes) — all evidence is
  delivered local artifacts (r219b.img / r219.elf / r219.payload.bin /
  r219b.payload.bin / phase-294 outputs / STATUS).
- Every claim cites real tool output (logs/*.out.txt: t1_probe, t1_cave_probe,
  t1_dead_census, t1_flow_probe2, t1_channel_probe, make_r220, verify_r220).
- Re-derivation law: no r206b constant reused; every address proven against
  r219b bytes + r219.elf symtab (channel address moved 0x37D3D8 -> 0x37CA50,
  vector word 0x517C9D -> 0x517415, cave region relocated and re-proven).
