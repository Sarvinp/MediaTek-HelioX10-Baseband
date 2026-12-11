# HTC One M9e (himaruhl) MOLY Port — TOTAL ACHIEVEMENT REPORT
**For: any engineer or AI taking over this project. Date: 2026-12-07.**
Repo: `Sarvinp/MediaTek-HelioX10-Baseband` (fork of `gymgit/MediaTek-HelioX10-Baseband`, the 2015 MediaTek GPL drop).

---

## PART 1 — What the ORIGINAL upstream is (and its honest state)

**Upstream README (gymgit, 2015, 3 commits) says only two lines:**
> `# MT6795.baseband` — `MediaTek MT6795 (Helio X10) baseband source code`

That is ALL. No build docs, no device target, no known-issues list, nothing else. The upstream
author dumped the GPL source and never documented problems or intent. **Nothing was deleted on
purpose by upstream — there is no evidence of intentional removal**, because there is no
documentation at all to compare against. What the tree factually LACKS (and what we had to
build or work around ourselves):

| Upstream gap | Evidence in tree | What we had to do |
|---|---|---|
| **No HTC device target** — zero hits for `HIAU` / `himaruhl` / `M9e` project names | `git ls-tree` census | Created the HTC flavor via project `MT6795_HIAU` + `LWG_DSDS_CUSTOM` (build identity of r253+) |
| **Generic RF tables only** — `custom/modem/el1_rf/MT6795_LTE_MT6169_CUSTOM/lte_custom_mipi.c` ships generic/empty (NULL-fill) tables, no per-device calibration | NULL-fill rows `f39a3300`-style vs stock's real tables (R7 findings) | Extracted HTC stock tables from the phone's modem img (R5–R8), generated C initializers, ported GGE/UMTS/LTE events+data+TPC |
| **`libephy.a` is binary-only** — `ephy_rf_error_check.c` never shipped; the assert ladder (`:171/:105/:135/:111`) lives in prebuilt objects, unmodifiable at source | `mtk_rel/LCSH6795_LWT_L/LWG/lib/libephy.a` present, source absent, DWARF has no ephy CU | Reverse-engineered all check semantics from disassembly (R140/R161/R169/R170); fixed by feeding correct table DATA, not patching the lib |
| **Build system is 2015-era** — won't build on modern Linux as-is | `make.sh`/`make.pl`, ARM GCC 4.6 toolchain requirements | Branch `fix/linux-build-nvram-cgen-link`: toolchain sections, `-fcommon` fixes, NVRAM cgen link fix |
| **Stale prebuilt objects poison rebuilds** | R169: "fresh" builds reused old `libcustom.a` objects containing zeros | Law: delete `libcustom.a` + touch sources + full remake; `SIM_HOT_SWAP=SIM_SLOT_1` required in EXT.mak |
| **No image packaging for HTC loader** — MOLY emits 64B SSSS mini-header only; HTC kernel loader expects GFH V3-style framing + 148B EEEE tail | ROUND2 §1.2–1.3 | Envelope law: donor hdr64 verbatim + build payload + donor tail236 verbatim (r249→r251→r253 chain) |
| **SIM hot-plug / USIM vendor behavior** — generic tree lacks HTC's USIM path handling | campaign R49+ | `SIM_HOT_SWAP` config + force-USIM + vendor AT commands (branch `stable/htc-moly-cgmr-atcmd`) |

**Verdict on upstream:** the source is the complete generic MediaTek drop (both FDD and TDD
trees), usable and buildable after the modern-Linux fixes. Its "problem" is not deletion —
it is that a generic reference modem was never meant to boot on an HTC consumer device:
packaging, signature, RF calibration, and SIM behavior are all device-specific layers that
upstream never had and could not have shipped.

---

## PART 2 — TOTAL VIEW OF WHAT WAS ACHIEVED (the fork's work, R1 → R262-era)

### The two standing preconditions (solved once, inherited by every build since)

| # | Problem | Solution | Version/where |
|---|---|---|---|
| P1 | **Signature wall**: HTC kernel `SEC_CCCI` check rejects any non-HTC-signed image. The 148B tail is body-bound; the verifying key lives in the boot chain — NOT extractable, NOT forgeable | **Bypass, not solve**: 12-byte kernel patch at offset `0x68b544` — `sec_modem_auth_enabled()` forced to return 0 — loader logs `[AUTHEN] verify signature failed` honestly, then continues: `sign check ret value 0x40,0xd4! → sign check success!` | `boot-htcfix5.img` md5 `09969c5b`; later carried inside Magisk boot `04d235239cfb77072f412709dbc39888` (R2, §1.2) |
| P2 | **Image envelope**: wrong framing → GFH hunt fails → raw-load at offset 0 → MD hangs pre-clock | **Envelope law**: donor hdr64 VERBATIM (never recompute, incl. @0x3C) + own build payload + donor tail-236 VERBATIM. "Garbage header size" logs proven non-fatal noise (present in stock too) | ROUND2 §1.3, ROUND3 §1; applied r249→r251→r253→r262 |

### The wall ladder — each problem, its solve, its version

| Round | Problem (what blocked) | How solved | Version / artifact | Result on device |
|---|---|---|---|---|
| R1 | MD "never executes" (wrong conclusion from mangled img: header stripped + tail zeroed) | Diagnosed the round-1 packaging mangle; proved the test invalid | ROUND2 §1.3 | Re-test possible at all |
| R2 | Signature + entry-point doubt | htcfix5 bypass (P1) + entry proven correct (`signature_check_v2` → +64) | boot-htcfix5 | MD ROM vectors land correctly; boot assert reached = MD IS running our code |
| R3–R7 | DSP assert `RFD_MIPIevent.c:134 @FMC (0,0,0)` — NULL-table sanity check; binary grafting could not move the paras | Decided: source-port needed. Extracted HTC stock corpus (25 runs), decoded enums (PA=3/ANT=2), generated C arrays | plans in R7 report | Preparation for the first real fix |
| **R8** | DSP FMC assert persists through all binary pilots | **Full source port**: 14 LTE event arrays + 13 data arrays written into `lte_custom_mipi.c` (commits `6c3c768`, `006b1f8`), full remake, no-asserts patch re-applied by symbol | `r8b-prod.img` sha `28a01ce7` | **DSP assert ELIMINATED; 0 exceptions at init; stable RIL; USIM detected** — first clean custom boot |
| R49 | SIM stuck NOT_READY — FE01 readiness gate | Gate decoded and forced (see branch `exp/htc-rf-transplant`) | r49-era | **FIRST NETWORK REGISTRATION on self-built modem** (home PLMN, voice reg 2) |
| R66 | No live debugging of the AP side | gdbserver 7.6 + arm-none-eabi-gdb via `adb forward tcp:5039`, symbol breakpoints on `mtk-ril.so` | tooling | Live debugging for every later round |
| R69–R72 | AT+CIMI returns empty — IMSI never filled | `rmmi_cimi_hdlr @0x3b2114` decoded; CIMI thunk surgery; GET_IMSI wired; cache-fill thunk v2 | r69–r72 | Query chain fully reachable |
| R84/R92 | When does the query fire? | **T+8min kill-rild recipe** — timing sweep proves the phase | r90 base | Reproducible IMSI test; answer = GENERIC_FAILURE (3 tiers empty) |
| R93–R96 | Which SIM file index holds IMSI? | R94: file_idx is **DYNAMIC** (flows in `cnf msg+8`, never an immediate). R95: sweep img probing indices 0..39. R96 verdict: **SMU read path DEAD** (three strikes) | r95 sweep img | Wrong path closed with evidence; strategy redirected |
| R97 | Can we inject SIM-task messages directly? | Crafted 0x4BF message (6F07/idx0/size9/3F007F20) single-shot | r97 | No crash; **r97 became the stable long-lived test base** |
| R100 | r98 crash "inside our function" | **ARM-state veneer root cause** — pointer call through GOT veneer switches to ARM state; Thumb overwrite = undefined instruction | forensics | Whole crash class explained; binary-patch placement law |
| R110 | Registry-read alone fills IMSI? | Isolated single-variable test (6F07 only) | r110 | Caches still empty → registry alone insufficient |
| R124–R125 | Poisoned-handle class discovered | `sim_get_ps_info` ran but dereferenced uninitialized global (abort `0x70038F60`) | r124 | Data-abort taxonomy extended |
| R130 | Get real USIM AID from AP side | Route 2 attempted: Java/root AID injection — **blocked at 3 layers** (documented; JDK17+dex pipeline built as reusable tooling) | tools | Route honestly closed |
| R140 | Where does the assert filename literal live? | Proof: the filename string is NOT the assert's argument — supplied via exception/debug metadata path | analysis | Ended a wrong pursuit |
| R150 | "AT+CIMI works" claim audited | UNPROVEN on r97 — full rild memory dump (65MB) shows MTK dispatches via runtime-built AT descriptor tables, not C fn pointers | forensics | Evidence discipline restored |
| R160–R161 | The EPHY assert ladder (`:171` → `:105` → `:135` → `:111`) | **Gate-by-gate peeling** with one-change-per-flash builds: b6 nop mml1:387 → gone; b7 nop ephy:135 caller `@1eb464` → family gone; then **RX/TX DATA + TPC := Band1 → wrevent:529 ELIMINATED**; TTF 8s → 888s = walk goes 25× deeper per fix | r160/r161 b-series | Every STATIC assert killed; wall proven to be runtime data, not code |
| **R165–R166** | Is the crash the custom modem or the device? | **Decisive negative control**: stock MD on damaged NVRAM ALSO crash-loops (`:171` T+8s) → it's the NVRAM. Then the **AT channel was created**: atcid + `adb_atci_socket` static ARM client; gates opened with `AT+ATCI=1` and `persist.service.pct.mode 1→0` (AT&T PCT lock); `AT+CFUN=1` experiment: RF on → `:134` → EE reset loop; CREG stuck 1,2 — **registration impossible, proven at AT level** | no img; AT tooling | Causal chain closed link-by-link at AT level |
| **R167** | **Why does SP Flash stock flash always give bars?** (user's empirical observation) | **POISONED CALIBRAT root cause**: 39 all-zero + 24 header-only records from pre-project loss; every restore re-planted zeros. Stock flash WORKS because SP Flash **rebuilds NVRAM** → MD regenerates 284 records from compiled-in defaults. **Procedure: wipe `/data/nvram/md/NVRAM/CALIBRAT` → reboot → regenerate** | stock img `60ec997c` + wipe | **★ BARS ACHIEVED: REGISTERED IR-MCI (43211), in-service, Voice Regist 1, SignalStrength 17, ZERO asserts, SIM READY, data works ★** — "the cal was never missing; it was regenerable" |
| R169 | `ephy:105 SubFreq_Zero` violations in builds | 17 violating rows in 9 LTE DATA tables → **stock LTE table transplant** (`lte_custom_mipi_stock_tables.h`) → 0 violations in 22 ELF tables. ALSO discovered **stale `libcustom.a` objects** poisoning rebuilds → delete-lib + full-remake law; `SIM_HOT_SWAP=SIM_SLOT_1` required | `r169i.img`, `r169_clean.img` | First truly clean source build |
| R170 | `:111` TPC-section check | Full check-chain mapped: `mipi_subfreq_pre_scan @0x1eb898`, 48B rows, ≤10 unique freqs/slot collector groups | r170b ELF | Entire closed-lib validation architecture documented |
| R253-era (Nov) | `:135 (0,1,3)` — walker reads past unterminated EVENT tables | **EVENT tables realigned 48 B → 300 B**: 25 rows × 12 B (= walker row cap `cmp r5,#25` @0x1EB42E), terminator row V=0; pointer retarget `LTE_MIPI_RX_EVENT_TABLE`[1] → `0xF2798EF8`; verified EXIT-at-row-4, zero out-of-object reads; packaged per P2 envelope law | `evfix.img 7270669a473fd63302b40ed7252a1458`, `r264-padded.elf 2f518afb0327b97a3595e73fd8ecaca5` | The :135 wall's data-level fix, fully offline-verified (loader-compat + packaging audits) |
| R262 | Apply the padding to ALL tables | md5-gated server edit padding **all 120 active-branch EVENT tables** (RX/TX/BYPASS_TX) to descriptor-class size, `.orig-362` backup, FULL rebuild | `r262.img f40c7d39` (currently on the phone) | Built & flashed; campaign later parked at Phase-E gate |

### The one wall that remains (honest closing state)

**Custom-build full SIM READY**: bars/registration/SIM READY were achieved on the **stock modem
with regenerated calibration** (R167). On the **self-built modem**, everything up to the SIM chain
works (boots, CCCI, SIM I/O `AT+CCHO`→9000, registration reached at R49), but full READY never
converged — the remaining suspects are documented (EIND fanout, force-USIM dependency, DSP
NULL-walk under cal interaction). Everything needed to continue — the check-chain maps, the
table formats, the AT harness, the build laws — is in the branch histories and
`docs/campaign/` (275 reports + `IMG-IMPACT-INDEX.md` + `README.md` wall ladder).

---

## PART 3 — Where everything lives

| Thing | Where |
|---|---|
| Original upstream | `gymgit/MediaTek-HelioX10-Baseband` (2015 GPL drop; 2-line README, no docs) |
| This fork (campaign history) | `Sarvinp/MediaTek-HelioX10-Baseband` — branches: `master`, `fix/linux-build-nvram-cgen-link`, `stable/htc-moly-cgmr-atcmd` (tag `htc-moly-stable-v1`), `exp/md-boot-legacy-header` (dead end, documented), `exp/md-boot-htc-tail` (boot breakthrough), `exp/ephy-mipi-check-nop`, `exp/htc-rf-transplant` (main line R1→R52b) |
| Round reports R1→R169 | `docs/campaign/<round>/` — 275 files, one folder per round |
| Per-round device-impact table | `docs/campaign/IMG-IMPACT-INDEX.md` |
| Wall-ladder summary | `docs/campaign/README.md` |
| Build identity | `perl make.sh new HIAU LWG_DSDS_CUSTOM` on the Linux server → `build/MT6795_HIAU/LWG_DSDS_CUSTOM/bin/` |
| Flash method | file replace of `/system/etc/firmware/modem_1_lwg_n.img` (stock kept as `.bak`) — no partition flashing |
| Anchors | stock modem `60ec997c…`; boot-htcfix5 `09969c5b…`; Magisk boot `04d23523…`; r253 `89b2bfeb…`; evfix `7270669a…`; r262 `f40c7d39…` |

*Method throughout: Analyze → Map → Trace → Verify → Reproduce → Modify. One variable per flash.
Every claim pinned to an md5, VA, or file:line.*
