# EVX01 — Product Release Manifest Inventory (from 35e6294) — 2026-12-15

Read-only inventory of the authorized distribution, the historical archives,
and the build manifests. The independent product-provenance findings
accepted (the build-path divergence; the r234 HIMAR banner; the identical
84-byte profile rows).

## The central finding

**The inspected distribution contains TWO build projects — neither is the
stock's.**

| Build project | Location in the tree | Identity |
|---|---|---|
| `MT6795_HIAU(LWG_DSDS_CUSTOM)` | `make/MT6795_HIAU(LWG_DSDS_CUSTOM).mak` + `build/MT6795_HIAU/LWG_DSDS_CUSTOM/bin/` (its ELF `MT6795_HIAU_MDBIN…` + the generated mak) | the r234-era project; carries the same three reference DRDI rows |
| `LCSH6795_LWT_L(LWG)` | `make/LCSH6795_LWT_L(LWG).mak` + `build/LCSH6795_LWT_L/LWG/` | the current EVX01 project |
| **`MT6795_HIMAR_UHL/LWG_DSDS_CUSTOM`** (the STOCK's project — per its own DbgInfo build path) | **ABSENT from the distribution** | the stock binary's project; not delivered |

The build status report identifies the source drop as
`(FDD)MT6795.MOLY.LR9.W1423.MD.LWTG.MP.V24` — the V24 release the project
ported. The banner agreement (r234 says HIMAR_UHL too) does not certify a
project match — exactly as the review warns.

## The inventory (per the seven priorities)

| # | Artifact | Location | Provenance | Purpose | Status |
|---|---|---|---|---|---|
| 1 | Vendor release manifests | `mt6795_build_status_report.md` (the V24 build summary), `REPORT-r211j.md`, `compile_verno.sh` (the version stamping) | the project's own build records | the build-status/version history | **Present, independently verified** (read this pass) |
| 2 | Product-specific makefiles | `make/LCSH6795_LWT_L(LWG).mak` + `make/MT6795_HIAU(LWG_DSDS_CUSTOM).mak` + the common make set | the V24 source drop | the two available project configs | Present — **the HIMAR_UHL product mak = MISSING** |
| 3 | Board-revision / RF config docs | none found (the DRDI/RF custom files carry no board docs) | — | — | **Missing from the distribution** |
| 4 | DB schema / provisioning records | the BPLGU MDDB (binary, in hand) + the phase-375 decoded EVENT class | HTC's binary; no schema docs | the RF data pairing | Binary present; **the schema/provisioning docs missing** |
| 5 | Official config package deps | the per-band data library (lte_custom_rf.c) + the reference DRDI rows | the MTK reference | the RF content | Present (reference); **the product package = owner-only** |
| 6 | Historical source-delivery inventories | `missing_libs.txt`, the make.ini.orig-290/309/314/316 backups, the custom .orig/.bak trail | the project's delivery history | the drop's completeness record | Present (reported; the completeness itself unverified) |
| 7 | Signing / verification process | the stock's htcfix record (the signature chain) + OUR hash/readback chain | the campaign records | the trust chain | **No approved custom signing process exists** — owner-only |

## Classification (per the required distinction)

- **Present and independently verified:** the two project maks + their build
  outputs; the V24 build report; the version tooling; the stock artifacts
  (img/DbgInfo/MDDB — full hashes); the three reference DRDI rows (in the
  tree AND both custom ELFs).
- **Reported but unavailable for verification:** the original V24 source
  drop's completeness (missing_libs.txt's own content unverified this pass);
  the "untouched reference file" claim (mtimes/comments only, as the review
  notes).
- **Missing from the inspected distribution:** the HIMAR_UHL product project
  (the mak + its config); the board-revision/RF documentation; the DB
  schema/provisioning/migration records; any approved custom signing route.
- **Available only from the platform owner:** the HIMAR_UHL product package
  (the RF config rows + the intended zero-length entries + the Band-1
  pairing rules + the dynamic-vs-static mode); the board-to-build mapping;
  the authenticated release procedure.

## The final dependency inventory

The compliant custom build requires: (1) the **HIMAR_UHL product RF
configuration** — the only form in hand = the stock binary (not a source
manifest); (2) the Band-1 EVENT/DATA pairing rules + the A-vs-B resolution
(kept separate); (3) the SIM re-entry correction's compiled validation
(kept separate); (4) an approved packaging/signing route (none demonstrated).

## The smallest specific request to the platform owner

> "Provide the original **MT6795_HIMAR_UHL / LWG_DSDS_CUSTOM** product
> configuration package for release 1.1506V24P59.2508.1112_HTW — specifically
> the project makefile, the RF/DRDI band-profile rows (with the intended
> zero-length entries and the Band-1 EVENT/DATA pairing), and the approved
> packaging/signing procedure. If the package is binary-only, state that
> explicitly."

A binary-only answer clarifies availability but leaves the custom source
build blocked at the configuration dependency.
