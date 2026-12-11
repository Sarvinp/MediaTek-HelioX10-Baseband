# modem-ver-212 — r212a: phase-246 IMSI-ctx fix (FC-S1 rank-1), full source rebuild
2026-11-07. Build per phase-246-imsi-ctx-fix (INBOX top 2026-11-06 23:0x). FLASH STAYS
HERMES-ONLY and waits for a bootable OS (AUTO-FLASH HOLD unchanged).

## Change (single-file tree edit, .orig-246 backup)

custom/modem/common/ps/custom_imsi_thunk.c (backup custom_imsi_thunk.c.orig-246,
md5 3e619c072c75d3056c13f4353b41b839):
- extern kal_uint8 sim_context_g[] (prebuilt sim2 GLOBAL @0xF37684A0, 5344 B =
  2 slots × 0xA70; extern links, zero new ABI).
- phase246_build_seed(): deterministic 9 B IMSI seed — captured my_imsi re-encoded
  when my_imsi_valid (BCD-clean), else the historic r187-proven block
  08 09 34 12 01 09 76 06 88 (htc_imsi_hist246 @ELF 0x74ECDC).
- Inside the R124 fire block (fill_ticks 60..61 single-shot UNCHANGED): seed
  ctx+0x490, then sim_get_ps_info(0, (kal_uint32)sim_context_g) — the ONLY
  non-insertion edit (INBOX-mandated; replacing (0,0) avoids a double 0x54A send
  whose garbage second IND would overwrite the valid one at common+0x6D8 via the
  unconditional handler memcpy @0x493A5C). usim_initialization(0,0), l4c_smu_read_
  sim_req, all my_imsi_valid capture guards: untouched.
Patched file md5 96767ef329229d5133e6f1cf315f5787 (verified EXACT on the server).
Diff: phase-246-imsi-ctx-fix/imsi_ctx_fix_phase246.patch (beca9650a4bdf502c78605b639ba9a1f).

## REA corrections vs the INBOX text (evidence-first; full cites in
## phase-246-imsi-ctx-fix/REA-EVIDENCE-246.md)

1. Validator layout: nwsel_check_imsi_validity @0x490DC8 requires byte0 ∈ 4..8,
   byte1&7==1 (bit3 = odd flag), BCD nibbles p[2..N] ⇒ **byte0=0x91 FAILS** (range
   guard). The r187-proven block passes (r187 handler COMPLETED precedent).
2. param+4 fill is UNCONDITIONAL: sim_get_ps_info @0x4E38D0 memcpys ctx+0x490 →
   param+4 @0x4E3AE4 regardless of the EF-read gate (0xA00 check @0x4E3984 only
   sets the sl-block flag @0x4E398A/0x4E39BA). Dead-card failure does NOT block
   the seeded IMSI. Linear send 0x54A dst 0xB0 @0x4E3D06 ⇒ handler memcpy
   @0x493A5C → gate @0x493A6A (target effect chain, byte-cited).
3. ELF proof of the fix compiled in (r212a.elf): htc_imsi_try_fill GLOBAL
   @0x6A7455; `add.w r1, r3, #0x490` @0x6A74EA (seed loop); `bl 0x4E38D0`
   @0x6A74FE (producer, real ctx); `bl 0x4F0028` @0x6A750E (usim, unchanged).

## Build (FULL, server 172.16.150.217)

- perl make.sh new with PERL5LIB='.:tools/perl' — the tree's tools/emigenMD.pl:659
  uses `require "tools/emiGenSP.pl"` (no ./ prefix) which modern perl (5.34, no
  '.' in @INC) cannot resolve once EMI outputs are cleaned; env-only workaround,
  ZERO tree edits (see REA-EVIDENCE-246.md §4). Log: r212a_new.log
  (a8983d0718c28f4108aeb9c1319a3b8a), finished "Done." 07:27:33 server time,
  only the pre-existing benign kal_error_str/PSTrc warnings.
- Outputs pulled 2026-11-07 and re-hashed locally:

| artifact | md5 | size |
|---|---|---|
| r212a.img (hdr64+payload+tail236, boot-proven r211k envelope verbatim) | `d35bef0573b7a17560d1cfbbb9a7580c` | 9,001,116 B |
| r212a.payload.mdbin | `5d1f62288215340ab2584d7d03d3daf1` | 9,000,816 B |
| r212a.elf | `9924f5e9b69203bb9820b4eee23a4dc9` | 14,812,281 B (r211k: +49 B) |
| BPLGUInfoCustomAppSrcP_...r212a | `da34c637e2b5bf346735ed2b20f579db` | 7,930,557 B |

- Container: hdr64 (SSSS, family ba376865, size field @0x3C = 8994188 CONSTANT —
  verified equal across r211a..r211k + stock; NOT payload length) + payload +
  trailer236, all byte-identical to the flashed r211k envelope (8cc96e41).
  make_phase246.py regenerates r212a.img byte-exactly (d35bef05) — determinism proof.

## Flash + verdict plan (Hermes)

FLASH BOTH (file-level, per R211K-RUNBOOK): r212a.img → /system/etc/firmware/
modem_1_lwg_n.img + r212a BPLGU DB → /system/etc/mddb/ (paired, per FOUNDATION §3).
Verdict oracle (phase-245/246 falsifiers):
- handler exits @0x493A6A again ⇒ ctx slot/offset or seed path wrong (F1) — recheck
  slot1 / interior-erase hazard (REA-EVIDENCE-246.md §5).
- handler completes + SIM leaves NOT_READY = BREAKTHROUGH (FC-S1 confirmed).
- handler completes + SIM stays NOT_READY, no crash ⇒ next wall = reg_init class
  (F2, r187 precedent) — instrument next phase.
- Any 3661119-type(4/5) assert = the pre-existing boot-assert class, separate from
  this fix (r211k lineage never soaked; do not conflate).
Rollback anchors: r206b cbddd922 img + stock DB 5353d505 (file-level method).

## Hermes acceptance + corrections (INBOX 2026-11-06 23:4x, folded)

- Hermes independently verified the build, patch-in-binary (seed bytes at MDBIN
  0x74ECDC, absent in the r211k payload) and packed r212a.img d35bef05 (verbatim
  envelope law). opencode's make_r212a.py REPRODUCES that img BYTE-EXACT
  (determinism run recorded 2026-11-07) — the two independent packs agree.
- Correction 1: the phase-folder r211k.img convenience copy was redundant
  (md5-collision class) — REMOVED; donor referenced at ../modem-ver-211/r211k.img.
- Correction 2: the container family tag is ba376865 @0x30 (not the early-era
  "y{y{" of modem-ver-2/pack_modem.py); packers now assert the donor's own tag
  and never patch @0x3C (constant 8994188 across r211a..r211k + stock).
- Rebuilt index.json after the removal (phase-246-imsi-ctx-fix/index.json).
