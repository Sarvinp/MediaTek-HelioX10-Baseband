# EVX01 — Evidence Provision & the A–E Resolution (from feb929b) — 2026-12-15

Read-only; the requested originals located and their exact paths recorded; no
new analysis beyond the classifications.

## The supporting documents (as located)

| # | Requested | Located at | Status |
|---|---|---|---|
| 1 | The Phase-375 mipi-table-comparison | `D:\HTC-Modem\phase-375-readonly-2026-12-07\mipi-table-comparison.txt` (+ `.json`, `compare-mipi-tables.py`) | ✅ present (the Dec-7 audit) |
| 2 | The Phase-375 REPORT.md | **NOT FOUND under that name.** The phase-375 record set = the comparison files above + `REVISED-PLAN.md` + the capture set (main/radio/state/kmsg caps) + the summarizer scripts + the evx01-trial/trial-kit trees | ⚠️ named report absent — flagged, not substituted |
| 3 | The checksum verification report | `stock-after-trial/artifact-and-nvram-metadata.txt` + `artifact-and-nvram-hashes.json` (the full md5 set: the stock img `60ec997c`, the NVRAM per-file hashes, the MDDB `5353d505`) + `evx01-trial-kit/00_md5s.txt` | ✅ present |
| 4 | The stock/EVX01 compatibility manifests | the kit's `00_md5s.txt` (the pinned stock trio + the EVX01 DB) + the hashes.json above + the trial-1 flash record (TRIAL-RESULT-20261211.md: the full pinned set) | ✅ present |
| 5 | The vendor documentation for the calibration schema | **NOT AVAILABLE** — the schema is closed-source MOLY; the project holds decoded artifacts only (the MDDB/EL naming from the reverse-engineering) | ❌ absent — a real gap |
| 6 | The three TX/RX differences report | = item 1 (mipi-table-comparison.txt: "a Band 1 TX difference and two conditional RX payload mismatches") | ✅ present |
| 7 | The packaging/authentication requirements | TRIAL-RESULT-20261211.md (the htcfix6 signature-bypass chain, the TWRP file-level route, the sha-verified pre/post) + the campaign's pack format (the 64-B header + the payload + the 236-B tail + the full-readback verification) | ✅ present |

## The A–E evidence questions

**A. Does the Round-16 zero-type record 4 correspond to the BandNone slots
12–14? — UNKNOWN.** The #17/Round-16 frame's "record 4" = the index in the
runtime COMPOSITE walk (`mipi_combine_data` over the composed table — the
local 0x526C matched the mode-0 table); the Phase-375's "slots 12–14" = the
slots of the IMG's per-band descriptor walk (the BandNone destinations).
**These are two different index systems and no mapping between them was ever
built.** The equivalence is NOT established; my compatibility report's
phrase "the walk into the BandNone records" over-stated the linkage — the
accurate statement: the #17 walk entered a zero-type record in the composite;
its provenance (which stored slot it derives from) is UNMAPPED.

**B. Checksums: integrity or semantics? — VERIFIED (integrity + cross-source
consistency) / INFERRED (semantics).** The Phase-375 audit proves the records
pass their NVRAM checksums AND match the pre-corruption store copy AND the
MDDB decode byte-for-byte = integrity + consistency across three sources.
The SEMANTIC validity (zero = the correct placeholder for those entries) is
NOT independently established by any vendor document; the strongest witness =
**the stock's SIM READY with the same records** (an operational, not
documentary, semantic proof) ⇒ INFERRED.

**C. HIMAR_UHL ↔ LCSH6795_LWT_L equivalence? — INFERRED.** The evidence =
the device's DbgInfo filename (`…_LR9.W1423.MD.LWTG.MP_MT6795_HIMAR_UHL_1_1506V24P59…`),
the build target name, and the operational fact that both images boot on this
handset. **No authoritative hardware-compatibility record (an HTC/MTK
cross-reference) exists in the project** ⇒ INFERRED (naming + operational).

**D. The three table differences → the ePHY failure: direct or inferred? —
INFERRED.** The deltas exist (the Phase-375 audit); the assert occurs (the
first flash + #17); the first-flash record's own analysis says the EVFIX
300B-terminated EVENT tables "changed the walk inputs." **But no experiment
ever isolated the three deltas (each or together) as the assert's trigger —
the causal link is coherent and stock-consistent, yet undemonstrated
delta-by-delta** ⇒ INFERRED (strong).

**E. A vendor-supported authenticated deployment route? — VERIFIED
(negative).** The first-flash record: `[AUTHEN] verify signature … failed
(honest: no key exists)`; `[SFMT_V2] verify fail (unlock)`; the htcfix6
bypass = the only route by which ANY custom image executes. **No
authenticated custom deployment exists; the stock configuration is the only
signature-verified one.**

## The concise evidence matrix

| Claim | Class | Basis |
|---|---|---|
| Same release family / RF variant / schema (stock vs EVX01) | INFERRED | the DbgInfo naming + the shared MDDB pairing + both boot |
| The zeroed records = integrity-passing, cross-source consistent | VERIFIED | the Phase-375 audit (3-way match) |
| The zeroed records = semantically valid placeholders | INFERRED | the stock's READY on the same data (no vendor doc) |
| The composite record 4 ↔ the BandNone slots 12–14 | **UNKNOWN** | no index mapping exists — an identified gap |
| The 3 table deltas cause the ePHY assert | INFERRED | the coherent mechanism + the stock's contrast; not isolated |
| No authenticated custom deployment route | VERIFIED | the signature-fail record + the bypass chain |
| The re-entry defect / the contracts (V5) | VERIFIED (source/ELF) | the pinned files + the disassembly |

**The correction carried forward:** the compatibility hypothesis stands as
the LEADING hypothesis (per the owner's acceptance), with its two weakest
links now named precisely — the un-mapped composite↔slot correspondence (A)
and the undemonstrated delta-level causation (D). Both are closable offline
(the record-provenance mapping; the delta isolation in a build) — neither
requires the retracted "reference pair."

No firmware, calibration, configuration, or security-control modification;
no subscriber data; no build/relink/flash/reboot/push.
