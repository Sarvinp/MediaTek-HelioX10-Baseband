# EVX01 Engineering Evidence — Investigation 10/10 (Technical Appendix)

**15 December 2026 · Read-only cycle close-out · Labels: [DV]=DIRECTLY VERIFIED,
[HR]=HISTORICAL REPORT, [SI]=SUPPORTED INFERENCE, [UN]=UNVERIFIED,
[CT]=CONTRADICTED, [SUP]=SUPERSEDED**

## 1) Revision chronology (build / deploy / report / observation separated)

| Revision | Built | Deployed | First failure observed |
|---|---|---|---|
| V24 public source | pre-campaign | never | — |
| r211a/r211b | 11-03 | 11-03 | ePHY type-5 assert (site 105→135 era) |
| r219b | 11-08 | 11-08 15:1x | type-4 structural wall @306.9 s; NOT_READY |
| r234 (restore) | 11-09 18:15 | 11-09 (Hermes soak) | starved-context class; NOT_READY |
| r236 (OPT-B1) | 11-09 20:21 | 11-09 (Hermes soak) | gate-unsatisfiable class; NOT_READY |
| r240 (FIX-1) | 11-09 21:0x | r240-prime (A/B) | md_s frozen; DB-independent |
| r246 | 11-10 | 11-10 15:0x | **the first 521, mid-USIM-AUTH** (after the first ICCID+baseband reach) |
| r251 (verno001) | 11-10 20:0x | 11-10 20:06 | :135 ×3 (the EL-cache hit) |
| Phase-356 stock regen | — | 11-11 | 4×:171 + 3×nvram_main:2499 |
| r253 | 11-11 | 11-11 05:4x | STABLE-NO-REGRESS: :135×3 persists, SIM NOT_READY |
| Nov-23 HIAU rebuild | 11-23 | never | — (identity distinct from r234) |
| EVX01 (LCSH) | 12-03 17:20 | 12-11 | ePHY c:85 @ ~38.5 s; pre-SIM |
| r15 | 12-03+ | 12-11+ | 521 storm; the six-frame reconstruction |
| Stock #13 | factory | the campaign control | none — READY + registered |

The r260–r264 era = the post-r253 lineage records [UN — the details in the
elided tail]; the December observations = the r15/diagnostic line.

## 2) Artifact identities (hash-pinned)

r211a b6f23965 · r219b f85ff9a5 + DB 1ca5dce3 · r234 img 03e1ce4a / elf
23a819bc + DB 1f9b972d · r236 img 9c6cb815 / elf 4f0845b7 · r240 img (per
manifest) · r253 elf bb2140a4 / sha 4c6f46db · EVX01 53bcc828 → r15
b7c813b3 / sha ee3a6fc0 · stock 60ec997c + DB 5353d505 · the December
EL52 = prefix 26a65219 (the full digest = NOT in any authorized manifest
[DV by absence]).

## 3) EL52 historical timeline [DV/HR]

11-10 20:5x (phase-352 pre/post) = 68eeb6f0 → 11-11 (phases 353/356) =
68eeb6f0 (all three slots + the regen) → **the December reconciliation =
26a65219 (the short-pattern identity).** The transition moment = not
directly observed; the r253 window recorded ZERO EL writes; **the EL52
change ≠ the build-flavor transition** (r253 = HIAU/HIMAR_UHL [HR, the
final correction]; the version set = the phase-350's 114 substitutions, a
separate event). No writer claimed; no corruption inferred.

## 4) EVENT inventory reconciliation [DV]

Ordinary _000 vs the stock regen = 2/28 identical; .gone251 vs the regen =
28/28. The .gone251 = the r251-B quarantine (the pre-verno-revert synth
generation = the exact storm-era fsd feed [HR]). Both populations = generic
templates, no calibration density (the phase-355 F5). The EL49 difference =
the factory empty-TPC class (3d67651d, the 0xCDEF sentinel) vs the 3-row
template (a5c09242) — previously classified [HR].

## 5) Embedded version comparison (the final correction) [HR]

r211a↔r253 = 181/0 · r240↔r253 = 181/114 (the substituted set) ·
r253↔EVX01 = 181/0 · r253↔r15 = 181/0 · r253↔stock = 36.
⇒ the r253/EVX01/r15 version set = the r211a set; the stock = its own
mixed per-record set. The EL31/EL52 embedded: r240=003/003;
r253=000/001; EVX01=000/001.

## 6) SIM lifecycle evidence

Source: the phase-316 brace-placement defect (the work block outside the
r236_fired latch) [DV]. Compiled: r236 first (184-B helper; the 148-B
prefix identical to EVX01) [DV]. Device: r246's first 521 mid-AUTH (the
fatal path fully decoded: the system_error=3 → the case-3 handler → the
"SIM" task → fatal_error_handler(521,"SIM") @ the USIM-AUTH PC) [HR]; the
r15 reconstruction (fill_ticks=55, fired=1, 6×656 B) [HR]. Contracts:
the completion/cancellation and terminal-error propagation = unresolved
(the V4/V5-era standing conclusion). **A shared cause for r246 and r15 =
SUPPORTED but NOT proven** (identical fatal codes ≠ identical roots; the
r246 life = the first-AUTH-reach context, the r15 = the repeated-frame
context) [SI].

## 7) RF configuration comparisons

The seven genuine changes = the phase-324 E1–E7 (Band5-TX-DATA/EVENT,
Band17-RX-DATA/EVENT, Band3/5/8-RX-EVENT; the byte-copy sources documented;
non-curative — present when the :135 persisted) [DV/HR]. The CW ground
truth: the INITIAL/SLEEP rows differ (stock PORT1/ANT-USID7 vs ours
PORT0+PORT1/USID0), the ASM identical [HR]. The 288-B short DATA ×2 in
r211a→r15, not in stock; the 480-B primary in all [HR].

## 8) Failed-experiment inventory (with closure status)

| Experiment | Objective | Result | Closed? |
|---|---|---|---|
| r211a/b | the terminator + verno-bump fixes | the ePHY asserts moved; the walk still failed | yes (the site class named) |
| r219b/r217b/r218b | the SML content | the type-4 wall = content-independent | yes |
| r234 soak | the restore behavior | the starved-context class | yes |
| r236 soak | the ctx-gate | the gate unsatisfiable at boot | yes (the class-3 residual noted) |
| r240/r240-prime | the feeder fix | the DB-independent wall | yes |
| r246 | the tolerance stack | the kernel-class 521 wall | yes (the route formally stopped) |
| r247/r249 | the A/B DB + the ring | the :135 under both DBs; the :387 sibling | yes |
| r251/r251-B | the verno fix + the quarantine | the EL-cache hit named; the regen observed | yes |
| r253 | the AUTO_RECOVER revert | STABLE-NO-REGRESS; :135 persists | yes |
| The phase-340 CW walk | the zero-rows cause | SUPERSEDED (the parse defect) | yes — superseded |
| The phase-348 R2 | the config buffer | REFUTED by the stock bytes (phase-349) | yes — retired |
| The phase-355 L3 | the pre-injection | 0/66 injectable; dead at the data level | yes |
| EVX01/r15 (Dec) | the compliant trial | the ePHY c:85; the 521 storm | open (the current line) |

## 9) Outstanding assumptions (labeled)

- The December EL52's writer and full identity [UN].
- The #13 record-state prerequisite [UN].
- The profile-selection inconsistency [UN].
- The r246/r15 shared-cause identity [SI].
- The :135 invariance's persistence into December [SI].
- The re-entry fix's device behavior (never validated) [UN].

## 10) Source references

The evidence chain: this session's commits on campaign-results —
`a1f099d` (re-entry confirmed) → `77dbd12` (V4) → `e542ab8` (compliant
assessment) → `feb929b` (compatibility final) → `88da03b` (stock-artifact
compat) → `fc3263a` (RF repro) → `2843960` (INVEST-3) → `c1f8c45`
(INVEST-5) → `d8df87f` (INVEST-6) → `9e66b06` (INVEST-6-cont) → `cba4a92`
(INVEST-7) → `68d33e1` (INVEST-9) → this deliverable set. The primary
records: D:\HTC-Modem\htc-modem\htc-modem\ (the STATUS log, the phase
folders, the modem-ver folders) and the phase-375 trial directory.
