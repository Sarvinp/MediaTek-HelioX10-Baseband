# MT6795.baseband — HTC One M9e (himaruhl) MOLY Port

**Fork chain:** `gymgit/MediaTek-HelioX10-Baseband` (original 2015 MediaTek GPL drop) → `Dude100/MediaTek-HelioX10-Baseband` → **`Sarvinp/MediaTek-HelioX10-Baseband`** (this repo — the working campaign history).
**License: GPL-2.0** (inherited from upstream; all modifications below are distributed under the same license).

**Goal:** make a self-built MediaTek MOLY LR9.W1423 MD LWTG MP V24 modem run on the HTC One M9e (MT6795 Helio X10) — boot, CCCI, SIM, registration, bars.

---

## R2 — HOW THE SIGNATURE WALL WAS SOLVED (bypassed, not forged)

**The problem:** the HTC kernel's `SEC_CCCI` loader verifies the modem image signature before loading. The signature is a **148-byte, body-bound** value (a hash/signature over the image *content*) appended as the `EEEE` tail. Stock and MOLY tails are byte-identical because the tail *structure* is fixed — but identical bytes cannot validate a different body, so copying stock's tail onto a self-built image can never pass. **The verifying key lives in the boot chain — it is NOT extractable and NOT forgeable. There is no public/private key pair to find.**

**The solution (R2):** a **12-byte patch in the boot kernel** at offset `0x68b544`, in `sec_modem_auth_enabled()`:

```
movz w19,#0 ; nop ; mov w0,#0     (function now always returns 0 = "auth disabled")
```

packaged as `boot-htcfix5.img` (md5 `09969c5b…`), later carried inside the Magisk-patched boot image (`04d23523…`). This does **not** make verification pass — it makes the loader **continue after a failed verify**. The device boot log proves both halves:

```
[AUTHEN] verify signature ... failed        ← the real check runs and fails honestly
[SFMT_V2] verify fail (unlock)
[SEC_CCCI] file verify failed
sign check ret value 0x40, 0xd4! → sign check success!   ← the bypass: loader continues anyway
```

**Output:** the self-built modem **executes on HTC hardware** for the first time (MD entry was verified correct: `signature_check_v2` → load from file offset +64). From R3 onward the signature and header parse were never walls again — every later round (MIPI tables, asserts, SIM work) operated under these two standing preconditions:

1. **Bypass-kernel boot partition** (htcfix5 or Magisk boot containing the same 12-byte patch)
2. **Envelope law:** donor 64-byte SSSS/GFH header verbatim + own build payload + donor 236-byte `EEEE` tail verbatim (never recomputed; the "garbage header size" kernel logs are non-fatal noise — present in stock too)

![Signature wall → SIM READY ladder](docs/campaign/sig-ladder.png)

## PROGRESS LADDER — from the bypass to SIM READY

| Rung | Round | Wall removed | Version/artifact |
|---|---|---|---|
| 1 | **R2** | Signature + entry point: MD executes our code on HTC hardware | boot-htcfix5 `09969c5b` |
| 2 | **R8** | DSP FMC assert `RFD_MIPIevent.c:134` killed — HTC MIPI tables source-ported | `r8b-prod` sha `28a01ce7` |
| 3 | **R49** | **First network registration** on the self-built modem (FE01 SIM gate decoded+forced) | `exp/htc-rf-transplant` branch |
| 4 | **R97** | SIM I/O proven (`AT+CCHO` → `9000`); stable long-lived test base | `r97.img` |
| 5 | **R161** | EPHY assert ladder `:171/:105/:135` peeled gate-by-gate (one change per flash) | r161 b-series |
| 6 | **R166** | AT-command harness created (`AT+ATCI=1`, PCT lock off, `AT+CFUN=1` decisive experiment) | tooling |
| 7 | **R167 ★** | **POISONED CALIBRAT found** (39 zero + 24 header-only NVRAM records, re-planted by every restore) → wiped → MD regenerates 284 records → **REGISTERED IR-MCI 43211 · VoiceReg 1 · RSSI 17 · ZERO asserts · BARS · SIM READY** | stock `60ec997c` + cal wipe |
| — | R253-era | `:135` root fix: EVENT tables realigned 48 B → **300 B terminated** (25-row walker cap proven) | `evfix 7270669a` / `r264 2f518afb` / `r262 f40c7d39` |

**Remaining wall:** full SIM READY on the **self-built** modem — bars/registration were achieved on the **stock** modem with regenerated calibration. Everything else (boot, CCCI init, SIM I/O, registration mechanics, the whole assert ladder, calibration) is solved. Full handoff detail: [`docs/campaign/TOTAL-ACHIEVEMENT-REPORT.md`](docs/campaign/TOTAL-ACHIEVEMENT-REPORT.md), per-round reports in [`docs/campaign/`](docs/campaign/), device-impact index in [`IMG-IMPACT-INDEX.md`](docs/campaign/IMG-IMPACT-INDEX.md).

## LANDSCAPE SURVEY — no other fork or source ever reached SIM READY

**Fork census (all forks of the upstream, except this repo):** every other fork is an inert
mirror of the same 3 upstream commits (BalcanGSM, 2015). No fork has additional commits, no
build/flash work, no signature or SIM documentation — nobody else publicly attempted the port:

| Fork | State | Custom work / results? |
|---|---|---|
| `gymgit/MediaTek-HelioX10-Baseband` (8★) | 3 commits, last push 2015 | ❌ plain mirror |
| `Dude100/MediaTek-HelioX10-Baseband` (19★, 39 forks) | 3 commits | ❌ plain mirror |
| `akibsayyed/…`, `seatrix/…-1`, `ni0n/…`, `MohamedAtiea/…` | forks only | ❌ no modem work |
| `Zibri/…` (GitLab mirror) | 3 commits | ❌ mirror |
| `viscropst`, `vishalk17`, `tigerpulma`, `akibsayyed-1` | **DMCA TAKEN DOWN** | ⚠️ removed by MediaTek |
| **`Sarvinp/MediaTek-HelioX10-Baseband` (this repo)** | 209+ commits, full campaign | ✅ **the ONLY fork with build+flash+results history** |

**No successful SIM-ready custom MT6795 build exists anywhere public.** This campaign is the
only documented effort, and its results (boot → CCCI → SIM I/O → registration → bars on
stock+cal-regen) exceed everything else ever published. The R2 signature bypass + envelope law
remain unique public knowledge.

**⚠️ Legal note (DMCA):** MediaTek sent GitHub DMCA takedowns against several mirrors of this
exact source (`viscropst`, `vishalk17`, `tigerpulma`, `akibsayyed-1` + MT6795.kernel mirrors),
stating "all are Mediatek's proprietary". The 2015 "GPL release" was a forced/involuntary
disclosure; MediaTek's position is that the baseband source remains proprietary despite the
GPL-2.0 labels. This repo therefore carries takedown risk — keep mirrors/backups.

**Same-chip (MT6795-family) devices — baseband source availability:** the 2015 drop is the
ONLY MOLY source ever published for this chip. No other MT6795 device's baseband source was
released; stock images from the same-OEM flavor family are the only donor material:

| Device | Chip variant | Baseband source published? | Match to HTC M9e |
|---|---|---|---|
| **HTC One M9e** (this project) | MT6795 2.0 GHz | ✅ this repo (generic, no HTC parts) | — |
| HTC One M9+ / M9+ Supreme Camera | MT6795T 2.2 GHz | ❌ stock imgs only | **highest** — same OEM + flavor family; stock `md1img` + NVRAM = best table/cal donors |
| HTC One M9s / One ME / One S9 / Desire 830 | MT6795 family | ❌ stock imgs only | high — HTC flavor kin |
| HTC One E9 / E9+ | MT6795M | ❌ stock imgs only | high (M variant, same modem core) |
| Meizu MX5 | MT6795T | ❌ none | medium |
| Xiaomi Redmi Note 2 / Note 3 | MT6795(T) | ❌ none | medium |
| LeTV/LeEco Le 1 (X600) | MT6795 | ❌ none (dev DMCA'd, quit) | medium |
| Sony Xperia M5 (Dual) | MT6795M | ❌ none | medium-low (Sony flavor) |
| LeEco Le 1s, BLU Pure XL, Gionee E8, PPTV King 7, Lumigon T3, Creo Mark 1 | MT6795(T/M) | ❌ none | donor-img candidates |

**Closest available SOURCE trees for the same modem codebase (different chip):**

| Project | Chip | MOLY version | Value to this project | Link |
|---|---|---|---|---|
| Parrot043 "Modem For Wileyfox Spark+" | MT6753 | **LR9.W1444.MD.LWTG.MP.V79** (same LR9/LWTG line, newer rev) | Full MOLY source tree from a device that **shipped working with SIM** — its `custom/` tree shows what a production flavor populates vs our generic drop | [github.com/Parrot043/MOLY.LR9.W1444.MD.LWTG.MP.V79.P10](https://github.com/Parrot043/MOLY.LR9.W1444.MD.LWTG.MP.V79.P10) |
| cyrozap/mediatek-lte-baseband-re | generic MTK LTE | n/a (RE notes) | Cortex-R4 + Coresonic DSP architecture, DSP SIMT decode — relevant to our DSP-wall class | [github.com/cyrozap/mediatek-lte-baseband-re](https://github.com/cyrozap/mediatek-lte-baseband-re) |
| Comsecuris/mtk-baseband-sanctuary | incl. **heliox10_mm_fuzz** | n/a | Security research ON THIS CHIP: kernel CCCI sources + MD dump tooling + Helio X10 fuzzing | [github.com/Comsecuris/mtk-baseband-sanctuary](https://github.com/Comsecuris/mtk-baseband-sanctuary) |

**Next implementation step:** diff the Wileyfox MT6753 tree's `custom/` population against ours
to enumerate exactly which parts the generic drop leaves empty (production flavor vs reference
drop), and harvest stock `md1img` images from HTC M9+/E9/ME (same OEM flavor family) as
table/cal donors.

## Branches

| Branch | What it is |
|---|---|
| `master` | Upstream baseline + campaign docs + this README |
| `fix/linux-build-nvram-cgen-link` | Make the 2015 tree build on modern Linux (toolchain, `-fcommon`, NVRAM cgen link) |
| `stable/htc-moly-cgmr-atcmd` | First stable build: `+CGMR` format-string crash fix in `libl4.a` + 6 HTC vendor AT commands. Tag: `htc-moly-stable-v1` |
| `exp/md-boot-legacy-header` | Round-1 packaging experiment — documented dead end |
| `exp/md-boot-htc-tail` | **Boot breakthrough**: stock 148-byte tail graft → modem first boots |
| `exp/ephy-mipi-check-nop` | 16 ePHY validation asserts neutralized → stable boot |
| `exp/htc-rf-transplant` | **Main line (R1→R52b)**: RF tables from stock, SIM gate, first registration |

## Method & hardware

Analyze → Map → Trace → Verify → Reproduce → Modify. One variable per flash; every claim pinned to an md5/VA/file:line. Rebuild on a Linux server (`perl make.sh new HIAU LWG_DSDS_CUSTOM`), flash by file-replace of `/system/etc/firmware/modem_1_lwg_n.img` (stock kept as `.bak`) — never partition flashing. Device: HTC One M9e `himaruhl` (MT6795, MT6169 transceiver, Cortex-R4 MD + DSP/FMC), Magisk-rooted.

## Credits & license

- Original source dump: the 2015 MediaTek GPL drop (upstream of this fork chain)
- Port & campaign: Sarvinp (branch histories + `docs/campaign/` 275 round reports)
- **License: GPL-2.0** — same as upstream; all modifications in this fork are covered by the repo's [LICENSE](LICENSE)
