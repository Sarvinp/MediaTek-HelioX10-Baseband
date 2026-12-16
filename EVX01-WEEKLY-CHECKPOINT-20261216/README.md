# EVX01 Weekly Engineering Checkpoint — 2026-12-16

**The frozen candidate: RF-restoration** (ELF 5e508a64…, MDBIN ebdef60b…,
MAP 73c2f2b6…, paired DB 230ac89d…).

## 01 — Source snapshot correspondence [DV]

The RF-restoration tree `/root/moly-rfrestore-20261216` = the SIM-restoration
tree + exactly ONE input change: `mtk_rel/LCSH6795_LWT_L/LWG/lib/libephy.a`
restored to the authorized V24 original (MD5 0d25ddb1…, SHA-256 b641efd5…).
The SIM-restoration tree `/root/moly-simrestore-20261216` = the URX01 tree
+ three source changes (see 07_SOURCE_DIFFS). Both trees' originals
preserved as `*.pre-simrestore`.

## 02 — Build configuration & recipe [DV]

`perl make.sh new` (the molyq/lteq perl make.pl chain), env
`PERL5LIB=.:<tree>/tools/perl` (required — emigen fails without it);
stale-object hazard: purge `build/**/libcustom.a` before rebuilding (the
incremental archive otherwise re-links the old objects). No experimental
modifications in the recipe; the two documented failure/fix events are in
the build logs.

## 03 — Toolchain manifest [DV]

GCC 4.6.2 arm-none-eabi (symlink root `/opt/gcc-arm-none-eabi-4_6-2012q4`);
libc.a 877,830B (8bd3175a…), libm.a 513,870B (37fd0c9a…), libnosys.a
29,466B (61947f75…), **libgcc.a = armv7-r/thumb/libgcc.a 1,523,582B
(7fa47938…)** — the exact MAP LOAD path.

## 04/05/06 — The three baselines (all hash-verified EXACT [DV])

| Baseline | ELF | Location |
|---|---|---|
| A. URX01 (historical) | a136a9f4… | urx01-release-inputs/ |
| B. SIM-restoration | 38e3325d… | evx01-trial/simrestore/ |
| C. RF-restoration (CANDIDATE) | 5e508a64… | evx01-trial/rfrestore/ |

Paired DB: 230ac89d… (7,930,565 B). Evidence package: 4c293c06… (the
full tar.gz with both builds' ELF/MAP/MDBIN/logs + the restored libephy).

## 08 — Verification results [DV]

- Both RF validators = the real V24 bodies (`2de9f843`/`0b4630b5` heads;
  sections 176/84 B from libephy.a(ephy_mipi_data.obj)).
- All 8 UMTS RX payloads preserved (the URX01 tables).
- Zero experimental SIM symbols (htc_imsi_try_fill/cimi_read/5 keepers).
- Ordinary SIM chain linked (resolver/usim_startup_read/nwsel handler ×3).
- link.log = 0 errors; both MDBINs 9,010,380B; delta = 8 executable + 2
  timestamp bytes.
- The 134-archive census: 91 V24-identical + 28 generated + 9 replaced
  (codec/kdf/sss) + 4 toolchain + 2 object-modified (now resolved by the
  libephy restoration ⇒ 93 original-class).

## 09 — The release-blocker vs risk classification

| Item | Class |
|---|---|
| Approved firmware authentication | **RELEASE BLOCKER** (no documented route; owner-only) |
| The 9 codec placeholder archives | **RISK** (the voice-call service class; not shown to affect SIM/registration) |
| The CGREG/CAPL custom-table entries | **RISK** (both handlers linked; interception undetermined from static evidence) |
| The LTE 12/13 active-row + 5-RAM destinations | **RISK** (untested compatibility) |
| The RF walk's data mechanism (:85 family) | **RISK** (the restored validators' device behavior unknown — may trip or pass) |
| The product-config documentation | **RISK** (owner) |

## 10 — Device qualification decision: **NO-GO (prerequisites unmet)**

Approved authentication = ABSENT; supported target-hardware config =
UNDOCUMENTED; the rest verified. The handset stays exactly as-is (r15
research state, SIM NOT_READY). No flash/reboot performed or authorized.

## The acceptance plan (Phase 6 — for the future authorized run)

Same-candidate uninterrupted run: normal startup → CCCI/CLDMA → RF init →
genuine USIM APPSTATE_READY → Android READY → registration → measured
signal + bars → one approved service transaction → zero 521/ePHY/restarts
→ ≥25:20 stable post-registration observation. No artificial event order;
no synthetic/combined milestones. Benchmark: the December-8 stock control.
