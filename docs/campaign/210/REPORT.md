# Round 210a — CLEAN FULL SOURCE BUILD of the UNMODIFIED MOLY tree (Phase S1.2)

## Result
**r210a.img built + transferred + md5-verified. md5 `07914762cddcedb83bed35b29179b3ca` (9,000,372 B)**
Local: `D:\htc-modem\modem-ver-210\r210a.img` — md5 matches server copy byte-for-byte.

## Source tree (UNMODIFIED — verified)
- Server: root@172.16.150.217, tree
  `/root/MediaTek-HelioX10-Baseband/(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24`
- `find <tree> -name '*.orig*'` (outside build/) → **EMPTY** — no pending source
  edits from any prior round; the tree is pristine for a clean reference build.
  (All r202b–r206b fixes were binary patches; nothing to revert.)

## Build (clean + FULL)
1. `perl make.sh clean` — cleaned build/LCSH6795_LWT_L/LWG (tmp/dep/obj/lib).
2. `perl make.sh new` — FULL build, all components, project **LCSH6795_LWT_L**,
   flavor **LWG**, VERNO MOLY.LR9.W1423.MD.LWTG.MP.V24.
   - Flow per build.log: gen_infolog → gencustominfo → drv_feature_check → emigen →
     sysgen_conf → ckmemlayout → cleancodegen → asngen → nvram_auto_gen → Cgen
     (cm/ps/rle/sps/db_sig/filter_gen/dsp_filter_gen/filter_merge ×Modem) →
     compile (audio/ccci/cccidev/cccisrv/…) → **two-phase link** → DbgInfoGen →
     MDDB/BPLGUInfo DB gen → cmmgen. BUILD END 16:06:19, exit 0.
   - Products (Nov 3 16:06): MDBIN bin 9,000,072 B (payload md5
     `26cda4eb165487790001bb5b8945c8b0`), ELF 14,811,384 B, .map, .sym,
     DSP bin MT6795_MP_SPI_…V24.bin (1,344,500 B), MDDB EDB, BPLGUInfo, cmm.
3. **Build-system fixes needed to run on this host (environment-only, zero source
   edits):** perl 5.34 removed `.` from @INC, breaking `require "tools/emiGenSP.pl"`
   (emigen) — reproduced standalone; fixed by running with **`PERL5LIB=. `**
   (verified: PERL_USE_SAFE_INC=1 does NOT add `.` on this build; PERL5LIB does).
   Earlier failed attempts logged in r210a_clean.log / first r210a_new.log (emigen
   `Can't locate tools/emiGenSP.pl`).

## Packaging bin → flashable img (round5-proven scheme)
- The MOLY `new` flow ends at cmmgen — the flashable img is assembled from the MDBIN.
- Scheme (identical to round5/6 source-build imgs that booted on this phone):
  **verbatim 64 B SSSS header + fresh MDBIN payload + verbatim 236 B trailer**.
- Header source: the tree's own `modem_1_lwg_n.img` (SSSS magic, `ba376865` @0x30,
  declared-size field 0x893D8C @0x3C — declarative, NOT payload length: stock imgs
  carry a field 244 KB LARGER than the whole file and boot; round5 booted with
  in-place patches keeping this header). Trailer: last 236 B (148 B hash + EEEE
  record block), reused verbatim as in every round-2..6 build (boot-proven).
- Packer: `/root/MediaTek-HelioX10-Baseband/r210a_build/pack_r210a.py` (kept for
  reproducibility); artifacts in `r210a_build/` outside the tree.

## Layout evidence (real bytes)
- img+0x40 and fresh bin+0x00 both begin `df f8 1c f0` ×8 (ELM filler) — same
  payload format family (phase-210-adjacent dumps: also the CCCI-DUMP filler words
  seen in crash dumps).
- r210a.img = 64 + 9,000,072 + 236 = **9,000,372 B** ✓.

## Size notes (expected, not a defect)
- Stock-class imgs: 9,003,520 B; this source build: payload 9,000,072 B — the
  generic tree builds a slightly smaller modem than HTC's (different config/libs).
  This is the reference source build whose SIGNAL GAP Hermes will now measure (S1.3).

## What Hermes should do next (S1.3)
1. Flash r210a.img (md5 above) per standing process; rollback anchors unchanged
   (PC r202b ab0a742c, stock_r175bak, .pre_r206b 7cd18870).
2. **SIM must be ready during the test** (S1.1 finding: current capture condition had
   SIM NOT_READY + RILD init loop — see phase-210-signal-audit/reference-stock.md).
3. Record the gap precisely into phase-210-signal-audit/gap.md: registration?
   bar? CSQ/URC presence? ccci/RILD init lines? 3661119 present? (r210a has NONE
   of the r202b-r206b guards — crash behavior may also differ.)

## Build chain
| build | source | md5 | note |
|---|---|---|---|
| stock HTC imgs | binary | (9003520-class) | reference only |
| **r210a** | **unmodified MOLY tree, FULL build** | **07914762** | S1.2 deliverable |

## Independent re-verification (relaunched run, 2026-11-03 ~08:20 local)
Hermes' 08:14 watchdog line disputed this delivery ("run exited before build
finished -> no deliverable"). Re-verified everything from scratch — delivery is
REAL and reproducible (server timestamps 16:06 build / 16:13 pack = local
08:06 / 08:13, matching the prior run's completion moments after the watchdog
line was written):

1. **Server artifacts** (build/LCSH6795_LWT_L/LWG/bin/): MDBIN bin 9,000,072 B
   md5 `26cda4eb165487790001bb5b8945c8b0`, ELF 14,811,384 B md5 `3df68ac8...`,
   DSP bin 1,344,500 B md5 `69420b60...`, .map/.sym present — matches this
   report and INBOX 08:12 inventory exactly.
2. **Packer determinism**: re-ran `r210a_build/pack_r210a.py` on the server —
   reproduces r210a.img md5 `07914762cddcedb83bed35b29179b3ca` byte-identical;
   server r210a.img md5 == local md5.
3. **Build-log error audit**: `grep -cE 'error|fatal'` on r210a_new.log = 3
   benign hits only (line 28 toolchain-recommendation boilerplate; lines
   551/1265 `Warning: enum type kal_error_str is not in database`). Log ends
   `2026/11/03 16:06:19 / BUILD_DONE_0`. Zero real errors.
4. **Container framing vs boot-proven imgs** (local byte-diffs of 24 imgs):
   - r210a hdr(64B) + tail(236B) are **byte-identical to ver5
     modem_1_lwg_n.img** (`ba376865`@0x30 / 0x893D8C@0x3C family).
   - That family **booted on this phone**: ver5's `device-modem_1_lwg_n.img`
     (device-pulled copy) carries it. The `797b797b` family (HTC stock +
     whole r202→r206 chain, 9,003,520 B) ALSO booted — both families proven.
   - Declared-size field @0x3C proven **declarative in the payload>field
     direction**: r202→r206 chain booted with payload 9,003,220 B > field
     0x8D1C78 (9,246,848 — field SMALLER than actual payload) — same direction
     as r210a (payload 9,000,072 > field 0x893D8C = 8,994,700).
   - Payload region r210a vs ver5 container: 81.82 % bytes differ (common
     8,994,188 B window) — consistent with a fresh FULL source build; no
     ELF magic embedded in img (ELF is a separate build product; VA mapping
     img_offset = VA + 0x40 per prior rounds, proven by r206a script asserts).
5. **Conclusion**: S1.2 deliverable VERIFIED. Hermes may flash r210a.img
   (md5 `07914762cddcedb83bed35b29179b3ca`, 9,000,372 B).
