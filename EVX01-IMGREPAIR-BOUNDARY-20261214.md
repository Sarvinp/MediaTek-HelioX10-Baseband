# EVX01 — Custom-IMG Repair: Regression Boundary and Candidate Assessment (2026-12-14)

Read-only phase; r15 = the verified rollback (untouched); no flash/reboot/change.

## The comparison (all records verified this pass)

| Image | Custom changes | SIM outcome | The earliest verified divergence |
|---|---|---|---|
| Stock (`60ec997c`) | none | **READY + registered (flash #13)** | — (the reference) |
| The ORIGINAL EVX01 (`53bcc828`, the 2026-12-11 first flash, TRIAL-RESULT-20261211.md) | the fresh Dec-3 source build; **carries NONE of the r238-era ephy nop patch-set**; EVX01 DB `5d127fb2` | **NOT_READY — the ePHY RF assert loop** (`ephy_rf_error_check.c:85`, type(5), ~8 s cycles, RILD never completes) | the assert fires ~38.5 s into the FIRST MD start — **the failure is present in the original EVX01 image itself** |
| r15 (`b7c813b3`/`ee3a6fc0`) | the EVX01 + the sweep's byte patches (the ported ephy nop law, the r11 reporter-nop, the stack sizes to 4,800) | NOT_READY — **but the SIM phase is reached** (the b0-87 chain, the 521-in-PMCE, the ~11 s cycles) | past the ephy assert; the divergence = the 521 escalation in the SIM task |

## The regression boundary (the answer to Hours 0–4)

**The NOT_READY failure is present from the FIRST EVX01 image — no later patch
introduced it.** The lineage carries TWO stacked problems:
1. **The ePHY assert (the fresh-build class): PRESENT in the original EVX01,
   FIXED by the sweep's nop patches** (r15 reaches the SIM phase; the same
   assert re-appeared in the v3/v3b/v4 fresh links, which lack the sweep bytes —
   consistent with flash #18).
2. **The 521 SIM escalation: the CURRENT frontier** — appears once the SIM
   phase is reached; UNSOLVED on the EVX01 lineage (the r11 nop, the r13–r15
   stack sizes, and the r24x tolerance route all failed; READY is attributed
   only to stock).

## Hours 4–24 — the candidate assessment

- **No specific custom change is tied to the 521** (its cause = the campaign's
  open question; the RX/clock/RF-data families remain hypotheses). A minimal
  correction to the EVX01 lineage is therefore NOT evidence-distinguishable
  from a guess.
- **The stock-derived custom base** (the mission's permitted route): the stock
  image (the proven READY carrier) + the required custom changes as a small,
  independently verified byte-delta — the same technique as the proven sweep
  lineage, on a base whose SIM path works. **BLOCKING INPUT: the enumerated
  list of the project's REQUIRED custom changes** (what the deployed modem must
  do/contain beyond stock — e.g., which EVFIX-family tables/configs are
  mandatory). With that list, the delta can be authored, byte-verified against
  the pinned stock sha256, and pre-checked offline (the ephy-walk inputs, the
  affected data tables); without it, no candidate can be defined.
- The fresh relink (the ephy class), the rejected code cave, and calibration
  changes = excluded, per the mission.

## The next decision (within the budget)

Provide the required-changes list → the stock+delta candidate is authored and
verified offline (hours 4–24) → the Day-2 validation under separate device
approval (success = the custom behavior + SIM READY + registration + the
service check, no restart in the #13 observation window). If the list cannot be
provided, the exact hour-24 blocker = "the required-changes enumeration" and
the r15 repair stays at the W1/W3 evidence boundary.

**No image or patch record is missing** — the lineage (the original EVX01, the
r10–r15 sweep, the diag family, the rollback) and the first-flash record are
all present and hash-consistent.
