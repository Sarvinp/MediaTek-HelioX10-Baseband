# EVX01 — Final Evidence Reconciliation (from d0810e8) — 2026-12-15

Time-boxed read-only reconciliation. No simulation, no experiments, no device
work. The independent decision's facts accepted as stated.

## Newly established facts (this pass)

1. **The disk→runtime provenance chain is CLOSED:** the NVRAM disk copy
   (`CALIBRAT/EL52_001`, md5 `26a65219…`) has Band-1 records 4–5 = **zero,
   type 0x00** — exactly as both runtime snapshots ⇒ the runtime zeros are a
   faithful copy of the current disk; the conditional runtime writer did NOT
   zero them.
2. **The NVRAM CALIBRAT store is UNSTABLE across the eras:** the stock control
   pull (Dec 7) `EL08_000` = `6853241e…`; the current pull (Dec 14) =
   `3c6a9106…` — same size, different content ⇒ **the modem wrote to the
   CALIBRAT store between the stock control and now** (the crash-loop era —
   consistent with the recorded mid-loop checkpointing). The store is
   potentially contaminated by the custom-modem era.
3. **The stock-era state of the failing DATA records is UNRECOVERABLE from
   the existing artifacts:** the stock-era NVRAM pull has NO EL52_001 (only
   EL08 + the UL1 family); the phase-375 JSON's `stock_records` = the EVENT
   class only (EL31–EL3S); the raw MDDB does not contain the record bytes in
   searchable form (the structured decode covers the EVENT class); no stock
   runtime RF snapshot exists (the stock never crashed → no EE dump).

## Consequences for the open questions

- **The zeros' validity (B): UNDETERMINABLE** with the existing evidence —
  they are either the stock-compatible original state or the crash-era
  modification.
- **The RF failure now has TWO live, unproven, competing hypotheses:**
  (i) the build's table/walk differences (the Phase-375 deltas — unproven
  delta-by-delta), and (ii) **the crash-era NVRAM contamination** (new: the
  store demonstrably changed during the custom-modem era). A stock-era
  re-capture of EL52_001 would separate them in ONE check.
- The D-domain causation remains INFERRED/unproven; A (the record-4 ↔
  BandNone mapping) remains UNKNOWN; E (no authenticated custom route)
  remains VERIFIED-negative.

## The SIM lifecycle (assessed separately, unchanged)

The re-entry defect stands on its own three-layer evidence (source + the
pinned dump + the ELF contracts); the V5 correction and its five review
rounds are unaffected by the RF question. The unresolved ownership questions
(the cnf identity field, the system-wide cancellation availability, the
terminal-error dispatch contract, the context isolation requirement) remain
open exactly as the independent review states them.

## Missing evidence (the exact list)

1. A stock-era (or pre-crash) copy of `CALIBRAT/EL52_001` — absent from every
   artifact; recoverable ONLY by a device operation (a stock reflash + a
   fresh NVRAM pull, under separate authorization).
2. A stock runtime RF snapshot — never captured.
3. The NVRAM write log of the crash era (which records were written when).
4. The board-to-build mapping, the data-layout rules, and the authenticated
   release requirements — the platform owner's documents.

## Supported engineering options

- **O1 (the cheapest separating measurement):** with separate device
  authorization — flash the verified stock image, pull `EL52_001` fresh, and
  compare records 4–5: populated ⇒ the contamination hypothesis (the crash
  era zeroed them); zero ⇒ the build hypothesis strengthens. One flash, one
  pull, one comparison.
- **O2:** the source-level record-provenance mapping (composite ↔ stored
  slot) — offline, closable, does not decide the two hypotheses alone.
- **O3:** the platform-owner document request (the mapping/layout/auth
  requirements) — externally dependent.
- The compliant build: **NO-GO** (unchanged) — two live unproven RF
  hypotheses + no authenticated route + the acceptance gates open.

## GO / NO-GO

**NO-GO for the compliant source build.** The single most useful next
decision: authorize O1 (the one-shot stock-era EL52 re-capture) — it is the
only measurement that separates the two live RF hypotheses with one flash.
The SIM-side correction (V5) remains deliverable for engineering review.
Stock service remains the separately authorized contingency.

No firmware, calibration, or configuration modification; no subscriber data;
no build/relink/flash/reboot/push in this pass.
