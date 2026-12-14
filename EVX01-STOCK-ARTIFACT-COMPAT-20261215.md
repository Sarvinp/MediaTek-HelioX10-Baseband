# EVX01 — Stock Artifact Compatibility Analysis (from a9ae7ff) — 2026-12-15

Read-only. The exact stock control artifacts verified; the internal metadata
extracted; the compatibility matrix updated.

## Phase 1 — artifact verification (all MATCH)

| Artifact | Size | MD5 | SHA-256 | The #13 identity |
|---|---|---|---|---|
| Stock modem IMG | 9,248,164 B | `60ec997cf1af01ede6270801b902f33c` | `a12918d4a2c9ce12…45dfedc` | **ALL MATCH** |
| Stock MDDB | 7,973,673 B | `5353d505bee56ff8…fd96d09f` | `5e0491f022c5f2db…39e56e8` | **ALL MATCH** |

Both are the exact artifacts of the successful stock control #13 (and the
DB is the live device copy — verified earlier).

**The internal release metadata (newly extracted from the stock IMG):**
at offset 0x8B51FF: `9.2508.1112_HTW · LR9.W1423.MD.LWTG.MP ·
MT6795_HIMAR_UHL · 2015/11/12 12:46`; the build-path strings include
`mtk_rel/MT6795_HIAU/LWG_DSDS_CUSTOM/…` and `MT6795_HIMAR_HW`; the header
magic = `53 53 53 53` — **identical to the EVX01 image's header class.**

## Phase 2 — the compatibility matrix (stock vs EVX01)

| Dimension | Evidence | Class |
|---|---|---|
| Release family | both declare LR9.W1423.MD.LWTG.MP (the stock: the internal string; the EVX01: its banner) | **VERIFIED (artifact-internal)** |
| Hardware target | the stock declares MT6795_HIMAR_UHL and carries the HIAU build-path strings; the EVX01 = LCSH6795_LWT_L (the HIAU tree's LWG target) | **VERIFIED-internal** (the C-domain upgraded from INFERRED: the stock image itself contains the HIAU↔HIMAR correspondence) |
| RF variant | the paired DB = 1506V24P59 / 2508_1112 / HTW — shared by both (the live pairing) | VERIFIED (the shared, working pairing) |
| Image/pack format | the same header magic; both flash and execute on the same loader | VERIFIED (operational) |
| DB schema | the same BPLGU class and the same file in live use | VERIFIED (operational) |
| The zero-valued records' documented meaning | **no vendor documentation exists** | UNKNOWN (the standing gap) |
| The DB contains actual values | the Phase-375 EVENT-class decode matched the runtime/disk records ⇒ the DB carries actual default data (not structure-only) — **for the EVENT class**; the EL52-DATA class's presence in the DB remains undecoded | VERIFIED (EVENT) / UNKNOWN (DATA) |
| Missing vendor dependencies | none for the *build*; the schema/layout/auth documents = the standing documentation gap (O3) | documented gap |

Distinguished: firmware linked defaults (the IMG/ELF objects) · the DB
definitions (the BPLGU data) · the persistent calibration (the NVRAM store —
**demonstrably era-unstable**) · the observed runtime state (the snapshots).

## Phase 3 — the reconciled causes

| Hypothesis | Status |
|---|---|
| A. Firmware configuration incompatibility (the linked table deltas) | LIVE, unproven (no delta isolation) |
| B. Persistent data-version incompatibility / the crash-era NVRAM contamination | LIVE, unproven (the store demonstrably changed; the stock-era EL52 state unrecoverable offline) |
| C. Missing vendor configuration dependencies | NOT ESTABLISHED — the family/variant/format compatibility is now artifact-verified; the missing items are DOCUMENTS, not components |
| D. Independent SIM lifecycle defects | **CONFIRMED** (the re-entry defect, three-layer evidence) — independent of the RF question |
| E. Multiple simultaneous causes | **SUPPORTED**: D is confirmed and independent; the RF failure = A-or-B (undecided) |

"Do not assume stock defaults represent the handset's historical runtime
calibration": accepted — the stock's *linked defaults* ≠ the handset's
calibration history; the NVRAM's era-instability makes the historical state
unrecoverable from existing artifacts.

## Phase 4 — the compliant route

Unchanged: **no authenticated custom packaging route exists** (the signature
chain fails for any unsigned image; the stock = the only authenticated
configuration); a compliant build must keep every check — which leaves the
RF question (A-or-B) as the gate: with A, a source table alignment could
pass; with B, a data restoration would be needed (itself a calibration-class
operation). The separating measurement (O1: the one-shot stock-era EL52
re-capture) remains the cheapest decision point.

## Phase 5 — the decision-ready delivery

1. **Identities:** both stock artifacts = the exact #13 set (full hashes above).
2. **The matrix:** Phase 2 above — the family/target/format/variant compatibility = artifact-verified; the record semantics = unknown.
3. **Newly confirmed:** the stock's internal release metadata (LR9.W1423/HIMAR_UHL/9.2508.1112_HTW); the HIAU↔HIMAR internal witness; the shared header magic; both artifacts = the #13 set.
4. **Evidence:** the artifact-internal strings; the hash matches; the prior three-layer records.
5. **Previously incorrect assumptions now corrected:** the "reference pair missing" (retracted earlier); the C-domain INFERRED → now artifact-verified; the NVRAM-as-stable-reference assumption (corrected: era-unstable).
6. **Missing:** the vendor schema/layout/auth documents; the stock-era EL52_001; the stock runtime RF snapshot; the crash-era NVRAM write log.
7. **Options:** O1 (the separating stock reflash+pull, one device authorization); O2 (the provenance mapping, offline); O3 (the platform-owner documents); the V5 SIM correction for engineering review.
8. **Blockers:** the undecided A-vs-B RF cause; no authenticated custom route; the acceptance gates open.
9. **Time:** O1 = ~30–60 min under authorization; O2 = hours offline; a compliant build = only meaningful AFTER A-vs-B is decided — no honest ETA otherwise.
10. **GO / NO-GO: NO-GO for the compliant custom build today** — with the sharpened next decision: authorize O1 to separate the two live RF hypotheses; D (the SIM defect) remains independently deliverable.
