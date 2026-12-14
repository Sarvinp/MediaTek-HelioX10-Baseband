# EVX01 — Naming & Configuration Provenance: RESOLVED (from c6f6430) — 2026-12-15

Read-only. The independent naming evidence accepted; this review adds the
makefile-level resolution.

## The decisive evidence

| Item | Observation (this pass) |
|---|---|
| `make/MT6795_HIAU(LWG_DSDS_CUSTOM).mak` line 149 | **`override BRANCH := LR9.W1423.MD.LWTG.MP MT6795_HIMAR_UHL`** — the HIAU project's makefile DEFINES the product identity HIMAR_UHL = the stock's exact release string |
| The same mak, line 185 | `PROJECT_MAKEFILE_EXT = MT6795_HIAU(LWG_DSDS_CUSTOM)_EXT` — the external project config **is PRESENT**: `make/custom_config/MT6795_HIAU(LWG_DSDS_CUSTOM)_EXT.mak` (+ its `.orig-217` backup) |
| The r234 DbgInfoGen config | the generated DB filename = `…_MP MT6795_HIMAR_UHL_MT6795_HIAU_MOLY_…` = **BRANCH(product) + PROJECT** — the merged-name pattern explained |
| `make/LCSH6795_LWT_L(LWG).mak` line 149 | **`BRANCH = LR9.W1423.MD.LWTG.MP`** — the bare release, **WITHOUT the product suffix** |
| The r234 build log | `VERNO=MOLY.LR9.W1423.MD.LWTG.MP.V24` + the HIMAR BRANCH ⇒ the r234 = an HIAU/HIMAR product build |

## The A/B/C determination

**A — CONFIRMED (makefile-level, high confidence):** HIMAR_UHL is the
documented product identity (the BRANCH define) associated with the HIAU
build project. The stock release is an HIAU-project build carrying the
HIMAR_UHL product label. The naming is aliasing, not a separate project:
the merged DbgInfo filename = the BRANCH string + the project name.

**B — REFUTED:** no separate HIMAR_UHL makefile needs to exist — the HIAU
makefile IS the product project, and it plus its EXT configuration are both
present in the distribution.

**C — superseded by the above.**

## The refined remaining dependency

The project scaffold (the HIAU mak + the EXT config + the toolchain) is
PRESENT and is the correct product project. **What remains missing = the
product-specific RF custom CONTENT**: the tree's `lte_custom_drdi.c` carries
the MTK reference rows (the three profiles), not the stock's product band
rows (the 11-band list with Band 20). The stock's own RF custom files were
never delivered with the V24 drop — the exact open dependency. (The stock
binary + the device indicator remain the only in-hand form of that content.)

**The build-project error this resolves:** the EVX01 was built with the
LCSH6795_LWT_L(LWG) project (the bare reference, no product identity)
instead of the HIAU product project — a configuration-selection error now
demonstrated at the makefile level.

## The remaining uncertainties (unchanged, kept separate)

The Band-1 long-EVENT/short-DATA pairing (A-vs-B of the data provenance);
the SIM re-entry correction's compiled validation; the authenticated custom
release route (HTC = discontinued; no route demonstrated); the acceptance
gates.

## The supported engineering route (decision-ready)

1. Build from the **HIAU(LWG_DSDS_CUSTOM) product project** (present) — not
   the LCSH reference project.
2. Supply the **product RF custom content** — the remaining dependency;
   obtainable only from (a) the platform owner's archive (HTC = discontinued
   ⇒ unlikely), or (b) a reverse-engineered reconstruction from the stock
   binary + the device indicator (an engineering route requiring its own
   review and authorization; NOT a speculative substitution — every value
   must trace to the stock bytes or the device observation).
3. Apply the reviewed **SIM re-entry correction**.
4. The packaging/acceptance gates as frozen.

**GO / NO-GO: NO-GO for the build today** (the product RF content = the
standing blocker), with the dependency now EXACT: the stock's
`lte_custom_drdi.c`-equivalent product rows (and any sibling RF custom
deltas), not a makefile, not a vendor component, not a board doc.
