# MOLY→HTC Round 2 — Full Report (2026-09-19)
Workspace: `D:\htc-modem\modem-ver-9\` · Server branch: `exp/md-boot-htc-tail`
Status at time of report: **stock modem restored & verified** (baseband `1.1506V24P59.2508.1112_HTW`, SIM READY, LTE). Phone safe.

---

## 1. Answers to open questions from this round

### 1.1 Why did I only talk about ver-7 (and ver-8)? What about ver-1…6?
Honest answer: earlier this session I only opened the dirs I needed for the
tail/ELF comparison (ver-7 held the "stock ELF", ver-8 held round-1 logs).
That was incomplete — fixed now. Full inventory of ALL versions, with image
framing classified programmatically (first bytes + EEEE tail presence):

| Ver | Content | Images found | Framing |
|---|---|---|---|
| 1 | Boundary/symbol RE of stock img | stock pull, `modem_rebuilt_packaged.img` (tail MISSING), bare ROM bins | mixed — rebuilt img had **zeroed tail** already in v1 |
| 2 | `pack_modem.py` repack experiments | `modem_1_lwg_n_rebuilt.img` (8994488, SSSS+EEEE) | correct framing present early |
| 3 | single img | `modem_1_lwg_n.img` = **bare ROM, no header at all** | wrong framing |
| 4 | `stitched_hdr3c` header stitching | stitched imgs (9248164, SSSS+EEEE) | stock-size stitched |
| 5 | device pulls | both 8994488 SSSS+EEEE | correct framing |
| 6 | COPS-handler RE + ver6 test | staged/installed imgs (8994488, SSSS+EEEE) | correct framing |
| 7 | CGMR-fix era | `.patched`-family imgs (SSSS+EEEE) — **plus the mislabeled "stock ELF"** | correct framing |
| 8 | Kernel bypass + round-1 "legacy" test | `htc-legacy.img` (tail ZEROED, header stripped) | **mangled** |
| 9 | This round | pristine + splice variants | see §3 |

Key correction: many earlier versions DID have correctly-framed images
(SSSS header + EEEE tail). So "framing was always wrong" is false — the
framing was right in v2/v4/v5/v6/v7; only ver-8's round-1 legacy image was
mangled. What was missing in ALL rounds until now: the loader's own
diagnostics (the `[AUTHEN]`/`SFMT_V2`/`MD image header size` lines) were
never read off the device — we never knew the loader rejects the 64B SSSS
header until R2-A (§3).

### 1.2 "Why did sign check fail — didn't we bypass it with htcfix5?"
Both are true, and R2-A's log shows exactly how they fit together:

1. `[AUTHEN] verify signature ... failed` + `[SFMT_V2] verify fail (unlock)`
   + `[SEC_CCCI] file verify failed` — the REAL signature check ran and
   correctly reported our image as unsigned. The 148B tail signature is
   **bound to the image body** (it's a hash/signature over the content).
   Stock and MOLY tails are byte-identical because the tail STRUCTURE is
   fixed — but identical bytes don't validate a different body. Copying
   stock's tail onto MOLY can never pass a body-bound check.
2. Immediately after: `sign check ret value 0x40, 0xd4!` →
   `sign check success!` — this is the htcfix5 patch (`sec_modem_auth_enabled()`
   → `movz w19,#0; nop; mov w0,#0` at kernel offset 0x68b544) doing its job:
   it doesn't make verification pass, it makes the loader **continue anyway**
   after a failed verify.
3. So: signature ≠ the blocker anymore. What actually kills the boot is the
   NEXT stage — header parse (§3).

(Side note proven this round: the phone WAS running htcfix5 during R2-A —
`/proc/version` still shows the 2015 string because we byte-patched the
kernel without rebuilding it. Runtime behavior `[AUTHEN] fail → load
continues` is the fingerprint of the bypass kernel.)

### 1.3 The round-1 "legacy" image mangle, restated precisely
Round-1's script stripped the 64B SSSS header AND left a zeroed tail:
- On stock kernel that image produced plain `sign check fail!` (no bypass).
- Under htcfix5 the verify failure was bypassed, but then the GFH parse
  failed (`check 188`, `md check header not exist`, `MD image header size = 0`)
  → loader fell back to **raw load from file offset 0** → MD ROM base got
  the SSSS/zeros block; real code began at +0xdd. Any firmware would hang
  pre-clock like that. That is why round-1's "MD never executes on HTC
  hardware" conclusion was an invalid test.

---

## 2. What R2-A tested and found (executed 2026-09-19, this session)

Test: pristine MOLY build output `modem_1_lwg_n.img` (8,994,488 B,
sha256 `d89d839a…`, untouched build-system framing: 64B SSSS header +
ROM body + stock-identical 148B EEEE tail) installed to
`/system/etc/firmware/modem_1_lwg_n.img`, reboot, stock-side kernel
(htcfix5 active). Commands were the exact R2-A sequence (push → remount
copy → reboot → dmesg/grep → getprop), then the agreed rollback.

Result chain from `logs/r2a-pristine-stockkernel-dmesg.txt`:
1. `open /etc/firmware/modem_1_lwg_n.img OK` — kernel hex-dumps our header
   (`0x53,0x53,0x53,0x53,0x1,0x94,0x40,…` + ARM vectors) — it READS it.
2. `[AUTHEN] verify signature ... failed` → `[SEC_CCCI] verify failed`
   (expected — body-bound signature, §1.2).
3. `sign check success(0x40, 0xd4)` → bypass active, load proceeds.
4. `image size=0x893de4 … tail:148` → `MD image header size = -368773624`
   (= 0xea04f608, garbage; those bytes occur in-body, not in any header —
   the parser is reading past our 64B header hunting for a GFH it never
   finds) → `check 188` → `md check header not exist!`
5. Raw load anyway: `Load … size=0x893e78 to 0xb2000000` → MPU regions set
   → `md_power_on() ret=0` → `set MD boot slave` → `CLDMA clock is still
   off, retry=5…` then `CLDMA clock is on, retry=4` (clock eventually on —
   MD silicon alive).
6. **MD executes and immediately asserts**: `MD exception timer 2!`,
   `exception type(5): ASSERT`, WDT IRQ → `reset MD after WDT` →
   exception HIF 0/2/3/5 escalation → `aed_md_exception_api` —
   **the MD ran and crashed**, it did not hang silently.
7. Radio dead (`baseband` empty, `SIM NOT_READY`) → rollback executed →
   stock verified working.

**R2-A verdict: FAILED — but with the most informative failure so far.**
- Positive: MOLY code EXECUTES on HTC hardware (assert ≠ pre-clock hang).
  The round-1 "generic firmware can't run here" conclusion is disproven.
- The immediate suspect for the assert: the MD entered at the wrong place.
  Because no GFH was found, the loader raw-loaded from file offset 0 —
  MD ROM base got the 64B SSSS header block, code starts at +0xdd. The MD
  booted from ROM 0 = header garbage = assert. This is the SAME entry
  problem as round-1, now with the MD alive enough to raise an exception.
- Also possible: genuine early-init mismatch — but that CANNOT be judged
  until the MD enters at the right address (see next test).

## 3. Standing root-cause model (current best explanation)

The HTC loader (kernel ccci driver) only recognizes a **GFH V3-style
header** (the stock image's 284B/0x11C header, `SSSS`+GFH fields, code at
file+0x11C). The MOLY build system emits a 64B `SSSS` mini-header it does
NOT recognize → GFH hunt fails → garbage header size → fallback raw load
at file offset 0 → wrong MD entry (header block, code at +0xdd) → assert.
Prediction: an image where the ROM body starts exactly where the loader
will place MD ROM 0 (i.e. GFH-crafted image in stock framing, code at
+0x11C — like ver-4's `stitched_hdr3c` approach) should get past entry and
either boot (proving round-1 fully wrong) or crash deeper (real init bug —
then Step 2 transplant becomes relevant for real).

## 4. Changed files / branches / commits (this round)

Server tree `/root/MediaTek-HelioX10-Baseband/(FDD)MT6795…V24` — branch
`exp/md-boot-htc-tail` (from `stable/htc-moly-cgmr-atcmd` @ e2eced6):
- `4f023a6` — exp(md-boot): graft HTC stock 148B MD tail (EEEE region
  table) onto MOLY image [+ `tools/htc/make_htc_tail.py`, notes]
- `481060e` — analysis: round-1 legacy test invalid; pristine tail
  identical to stock
- `76dba66` — test(R2-A): pristine MOLY img fails load — no recognizable
  GFH, MD asserts (+ full executed-test notes appended)
Tree left on `stable/htc-moly-cgmr-atcmd`. No firmware source changes this
round (analysis + packaging only), so no source branch was needed.

PC `D:\htc-modem\modem-ver-9\`:
- `pristine-moly.img` (sha256 d89d839a…) — R2-A test image
- `modem_1_lwg_n.img.htc-tail.img`, `…rom0.img`, `…rom0-tail.img` —
  superseded variants (kept as record)
- `tools/make_htc_tail.py`, `analysis/ROUND2-ELF-TAIL-ANALYSIS.md`,
  `logs/stock-boot-full-dmesg.txt`, `logs/r2a-pristine-stockkernel-dmesg.txt`
  (R2-A evidence), `logs/stock-restore-boot-dmesg.txt`

Device: modem file restored to stock (verified); nothing else touched.

## 5. Recommended next steps (awaiting go — no device writes without OK)

1. **R2-B (decisive, ~15 min):** craft a GFH V3 header for the MOLY body in
   exact stock framing (284B header, code at +0x11C — reuse ver-4
   `stitched_hdr3c` work as the base; the header's size/checksum fields get
   recomputed for our body). Test = same push/copy/reboot cycle. If the MD
   gets past entry, the assert should move or vanish → then bars work is
   next (Step 4), and the "hardware init transplant" (Step 2) may be
   skipped entirely.
2. If R2-B still asserts: pull the AEE assert text (`/sdcard/mtklog/aee`,
   `/proc/ccci_ex_info` via `cat`, md1log) to read the MOLY assert file/
   line — that names the failing init directly (much cheaper than blind
   transplant).
3. Step 4 (signal-bar stack) stays queued behind a booting MD.

Risk: unchanged (file copy only, proven rollback). Time per round: ~15 min.
