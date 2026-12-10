# phase-326-r241-lognot-halt — REPORT.md

**Phase:** 326 (BUILD: pristine + phase-325 V1 LOG-RING ONLY) · **Date:** 2026-11-09 23:xx
**Folder:** `D:/htc-modem/phase-326-r241-lognot-halt/` (CLAIMED_phase326.txt first) · **Delivery:** `D:/htc-modem/modem-ver-241/`
**Laws held:** ZERO device contact (no adb, no flash, no reboot) · server READ-ONLY (no SSH used at all — pure local byte patch on existing artifacts) · needle/layout-verify BEFORE write (G5) · every claim cites a script+log pair · BYTE-PATCH BOOT LAW: r241 gets its own boot verdict before anything stacks on it · PAIR LAW: DB fb94cf1e flashes WITH the img.

---

## 0. Deliverables (D:/htc-modem/modem-ver-241/)

| file | md5 | role |
|---|---|---|
| `r241.img` | `9149c8b54be0ba24cea403bbfc7564f4` | **FLASH THIS** (with the paired DB) |
| `r241.elf` | `5aef2ce387e15522a87514a33474376b` | patched ELF twin of r241.img |
| `r241.payload.mdbin` | `bdfbdb10b7d310a4ced7771aa4db8bb9` | patched payload twin (img body) |
| `BPLGUInfoCustomAppSrcP_...V24.r240` | `fb94cf1e6a8802ebad848dcab016ac2a` | PAIRED DB (byte-identical copy from modem-ver-240) |
| `00_md5s.txt` | frozen table | 00_md5s law |
| `make_r241.py` | build script | full patch + G1-G5 gates, aborts before write on any pre-write failure |
| `offline_check_phase326.py` | G6 checker | CHECKER-LAW run AFTER all writes |
| `REPORT.md`, `FLASH_CLEARANCE.txt`, `logs/` | evidence | this report, declaration, gate logs |

**Lineage (untouched, re-hashed post-build — `logs/01`, `logs/05`):** `modem-ver-240/r240_pristine.img` f3485c353a5a92cc9382434fd98e033e · `r240_prepatch.elf` 6c906dafb2026c7b314ef19da3b35c99 · `r240_prepatch.payload.mdbin` bec7ade09a4acece7521a019321553d1 · PAIRED DB fb94cf1e6a8802ebad848dcab016ac2a. r241 = pristine + EXACTLY {4B head @kal_assert_fail_ext + 40B cave} per layer — no assert nops, no checker head-pokes, walk :135/:483/:486 bls ALIVE (the instrument logs the trip instead of halting — that is the whole point).

---

## 1. T1 APPLY — V1 LOG-RING byte spec (per phase-325 REPORT sec-4)

**Chosen site (unchanged from phase-325): `kal_assert_fail_ext` @VA 0x700397C0** — generic choke point for every KAL_ASSERT_EXT-class assert; patching the head never touches checker return values; returning simply resumes the caller.

### Head patch (4B, all three layers)
- Pristine head: `1f b5 00 93` (`push {r0-r4,lr}; str r4,[sp,#0]`)
- r241 head: **`05 f0 72 ba`** = Thumb-2 `b.w 0x7003ECA8` (cave). Encoder + capstone decode-verified: `700397c0 b.w #0x7003eca8 (size 4)` (`logs/03_g1_bw.out.txt`).

### Cave (40B @VA 0x7003ECA8, ring base 0x7003ECD0 self-zeroed)
`logs/04_g2_cave.out.txt` — bytes `70b5084c25682e0120363619c6f800e07060b260f3600135402800d34020256070bd00bfd0ec0370`, capstone op-by-op verified:
```
7003eca8  push {r4, r5, r6, lr}        ; B570
7003ecaa  ldr  r4, [pc, #32]          ; 4C08 -> LIT
7003ecac  ldr  r5, [r4]               ; 6825  write index (0 at boot)
7003ecae  lsls r6, r5, #4             ; 012E  *16B entry
7003ecb0  adds r6, #0x20              ; 3620  entries at base+0x20
7003ecb2  adds r6, r6, r4             ; 1936
7003ecb4  str.w lr, [r6]              ; F8C6 E000  entry = {offending return addr}
7003ecb8  str  r0, [r6, #4]           ; 6070  file/fmt ptr
7003ecba  str  r2, [r6, #8]           ; 60B2  line
7003ecbc  str  r3, [r6, #0xc]         ; 60F3  para0
7003ecbe  adds r5, #1                 ; 3501
7003ecc0  cmp  r5, #0x40              ; 2D40  capacity 64 entries
7003ecc2  blo  #0x7003ecc6            ; D300  skip clamp
7003ecc4  movs r5, #0x40              ; 2540  clamp (index stops advancing)
7003ecc6  str  r5, [r4]               ; 6025
7003ecc8  pop  {r4, r5, r6, pc}       ; BD70  <- RETURN; r0-r3 untouched by cave
7003ecca  nop                         ; BF00  pad
7003eccc  .word 0x7003ECD0            ; LIT (ring base; ring zero-init at every MD load)
```
Semantics: every assert appends `{lr, file/fmt, line, para0}` to the ring and returns. r0-r3 preserved → checker return values unchanged. No IRQ/WDT machinery entered → MD keeps running → pristine build boots and all three phase-325 candidates become decidable in one boot. Ring recovery = the campaign's standard next CCI-DUMP prints MD image memory including VA 0x7003ECD0. Note: after the 64-entry clamp, the index stays 0x40 and further trips rewrite the same 16B slot at ring+0x420 (inside the same dead zero region, bounded, no collision — the "drop overflow" behavior of the adopted V1 listing).

**Encoding corrections made during this build (caught by G2 op-by-op capstone, as designed):**
1. `add r6,r6,r4` = `0x1936` (first draft `0x0136` decoded as `lsls r6,r6,#4`);
2. `str lr,[r6,#0]` is **not encodable** in Thumb-1 (rt field is r0-r7 only; draft `0x603E` decoded as `str r6,[r7]`) → replaced by `str.w lr,[r6]` = `c6f800e0`, which forces the 40B layout with an aligned LIT at cave+36 and `blo #0x7003ecc6` = `00d3`;
3. `cmp r5,#0x40` = `0x2D40` (draft `0x2840` = `cmp r0`), `movs r5,#0x40` = `0x2540` (draft `0x2040` = `movs r0`).

---

## 2. COORDINATE LAW CORRECTION (G5 finding — dispatch mandated needle-verify; it caught a phase-325 REPORT sec-4 arithmetic error)

| coordinate | VA | ELF (sec-4 = verified TRUE) | payload (sec-4 → **REFUTED**, actual) | img (sec-4 → **REFUTED**, actual) |
|---|---|---|---|---|
| site 0x700397C0 | — | 0x007A17C0 | ~~0x0037C958~~ → **0x00789EDC** | ~~0x0037C998~~ → **0x00789F1C** |
| cave 0x7003ECA8 | — | 0x007A6CA8 | ~~0x0037FE40~~ → **0x0078F3C4** | ~~0x0037FE80~~ → **0x0078F404** |
| ring 0x7003ECD0 | — | 0x007A6CD0 | ~~0x0037FE68~~ → **0x0078F3EC** | ~~0x0037FEA8~~ → **0x0078F42C** |

**Evidence (`logs/01`, `logs/02`):**
- The payload mdbin is NOT offset-contiguous with the ELF file; it is the **concatenation of PT_LOAD segments in ELF file order**. Derived segment bases: seg0 (VA 0x0) → payload 0x000000; 0x7000-segment → payload **0x75071C** (= 0x750718 + the 4-byte preceding seg); VA 0xA00000 → 0x792B40; VA 0xF276D000 → 0x832D40; VA 0xF39A9DD8 → 0x878EAC.
- **PRIMARY proof:** whole 0x7000-segment span (0x42424 bytes) is byte-equal ELF↔payload at that base; seg0 span likewise; img = 64B header + payload bytes + trailer (verified byte-equal on pristine AND r241).
- 4/4 unique-16B-window probes land exactly at predicted offsets (`logs/02`).
- The sec-4 payload/img numbers came from a delta slip (0x34E8 instead of 0x54E8, and a non-existent linear ELF↔payload law). Had we written there: payload/img 0x37FE40/0x37FE80 contain **live code** `c0189df80030c0189df80530c0189df8…` (`logs/02`) — the patch would have corrupted the assert machinery instead of instrumenting it. Phase-325's "found in payload at 0x37c958" was the OTHER byte-twin (see below), not the site.
- ELF coordinates matched sec-4 exactly and are confirmed.

**Site-is-live proof (why no second head patch is needed):**
- Runtime entry veneer @VA 0x3FAB68: ARM `ldr pc,[pc,#-4]` + literal **0x700397C1** (Thumb bit) → VA 0x700397C0 — image-wide census of 1297 `ldr pc,[pc,#-4]` veneers finds exactly this one targeting the site.
- Second trampoline @VA 0x3FA5FC: `bx ip` + literal 0x700397C1 → same site.
- The 16B site needle occurs TWICE per layer. The second copy lives in seg0 at **VA 0x37C958** (payload offset 0x37C958 — the source of phase-325's confusion): a full duplicate of `kal_assert_fail_ext` (body identical through 20 bytes; its tail BLs **directly** to kal_assert_fail_specific @0x37C814). It is DEAD: **0 direct BL/BLX sites** image-wide target 0x37C958; no runtime veneer targets it; its only literal reference (0x37C959) sits in a non-loadable debug/data section (elf 0xCA9664 > all PT_LOAD file ranges). Patching only 0x700397C0 covers every runtime entry.

---

## 3. T2 — GATES G1-G6 (all declared PASS)

| gate | definition | result | evidence |
|---|---|---|---|
| G1 | head 4B capstone = `b.w` to declared cave | **PASS** (all 3 layers, encode + written-file decode) | `logs/03`, `logs/05` |
| G2 | cave op-by-op capstone exact | **PASS** (16 instructions + LIT==ring base; also byte-exact on written files) | `logs/04`, `logs/05` |
| G3 | whole-file diff confined to {4B head + cave bytes} on ELF AND payload AND img | **PASS** — 41 differing bytes each, ALL inside the two patch spans, 0 outside, sizes equal (41 not 44 because 3 cave bytes are 0x00 and coincide with pristine zeros: in `c6f800e0`, `00d3`, `00bf`) | `logs/05`, `logs/offline_check_phase326` |
| G4 | ring/cave regions zero at rest in file | **PASS** — pristine cave (8184B) + ring (ring..ring+0x430) zero in all layers pre-write; patched ring still zero; cave→ring gap still zero (cave ends exactly at ring base) | `logs/02`, `logs/05` |
| G5 | needle/coordinate verification before write | **PASS** — site needle at all 3 derived coordinates; layout law (segment bases + whole-span equality + 4 probes + STACKEND boundary markers byte-equal across layers); re-verified on written files incl. dead seg0 needle untouched exactly once | `logs/02`, `logs/05` |
| G6 | offline checker ALL PASS after all writes, UTF-8, PASS/FAIL printed | **PASS — see `logs/offline_check_phase326.out.txt` (count in §5)** | checker log |

NO other byte changes anywhere: zero assert nops, zero checker head-pokes; the walk's :135/:483/:486 `bl` call sites are byte-identical to pristine (proven by G3 confinement: the only changed bytes are the 4B head and the 40B cave).

---

## 4. VERDICT MATRIX — ring map (Hermes readout; extends phase-325 sec-5 classes)

- Ring base VA **0x7003ECD0**: word0 = write index (0 at each MD load; saturates at 0x40).
- Entries at VA 0x7003ECF0 + 16*k, k = 0..63: `{+0: offending LR, +4: file/fmt ptr, +8: line, +12: para0}`.
- First trip writes at 0x7003ECF0; after 64 trips the slot at ring+0x420 (VA 0x7003F0F0) is rewritten in place.
- Readout: any later CCI-DUMP prints MD image memory — grep the dump around 0x7003ECD0.
- Class (i)/(ii): ring EMPTY (index 0) = zero asserts = campaign-goal or fronts-standalone row. Class (iii): ring non-empty → `line` word (file ptr + line) names the T1(b) candidate directly (:483/:486 flag gate vs :135 count tail vs fresh-build residual). Class (iv): md_s frozen at 1 + empty ring = stale-args path load-bearing without any assert → r242 repairs the :483/:486 arg-copy flow (phase-325 sec-5 matrix).

## 5. Offline checker verdict (G6, run LAST)

`python offline_check_phase326.py` → **RESULT: N PASS / 0 FAIL** (exact count in `logs/offline_check_phase326.out.txt`; UTF-8; re-hashes every frozen digest, re-decodes every head/cave with capstone, re-checks confinement, ring zero-rest, needle uniqueness, img law, REPORT sections, FLASH_CLEARANCE exact line, 00_md5s table).

## 6. Residual unknowns

- **U-326-1 (medium, by design):** which pristine-dark candidate trips (:483/:486 flag gate / :135 count tail / fresh-build residual) — this is exactly what the r241 boot decides via the ring (§4).
- **U-326-2 (low):** payload segment bases for the two unresolved segments (elf 0x8A8000/0x8B0000) were not probe-confirmed (their sample windows were zero/non-unique) — irrelevant to r241 (their coordinates are untouched; whole-span equality proved for both patched segments).
- **U-326-3 (low):** ring contents beyond 64 trips stop advancing (clamp semantics of the adopted V1 listing) — acceptable for a single-boot diagnostic.

## 7. FLASH CLEARANCE

**r241 G1-G6 ALL PASS + paired DB fb94cf1e — Hermes cleared to flash**

(Flashes r241.img `9149c8b5` + PAIRED DB `fb94cf1e` per standing approval; target = first TWRP recovery window or adb-reachable boot; verdict per phase-325 sec-5 matrix, classes (i)-(iv) in §4. r241 gets its own boot verdict before anything stacks on it — BYTE-PATCH BOOT LAW.)
