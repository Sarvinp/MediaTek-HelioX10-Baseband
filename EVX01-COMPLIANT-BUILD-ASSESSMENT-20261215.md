# EVX01 — Compliant-Build Assessment & the Contradiction Resolution — 2026-12-15

From `e940626`; owner decision = Route A priority. Read-only; no build/flash.

## The contradiction — resolved honestly

The prior report's phrase "all checks preserved" was WRONG as stated. The
accurate decomposition:

1. **The boot-partition signature bypass (htcfix6):** a PRE-EXISTING device
   state, not a modem-image property. The custom ELF is unsigned (no key
   exists — the first-flash record says so explicitly); the boot bypass is
   the ONLY way any custom modem can execute on this handset. It equally
   accepted the stock image (#13 booted and served with the same boot
   partition). Classification: a device-level prerequisite of the whole
   campaign, inherent to unsigned custom firmware — **not a modem-build
   check, and not removable by any build route.**
2. **The ePHY nop sweep: a MODEM-IMAGE check suppression.** The 16-site nop
   set severs `ephy_rf_error_check.c` reporters — hardware-validation checks.
   A build carrying it VIOLATES the acceptance criterion "all existing
   security and integrity checks operational." A build NOT carrying it =
   the original EVX01 trial's verdict: **the modem dies at the ephy assert
   (ephy_rf_error_check.c:85, ~8 s cycles, pre-SIM)** — because the assert is
   a SYMPTOM of the underlying RF/MIPI data defect (the zeroed EL52_001
   records 4–5 / the CW tables — the twice-found suspect, phase-344 R1).

⇒ **The contradiction is real and unresolvable within the deadline: a
check-compliant custom build cannot pass ePHY until the underlying RF data
is corrected; the only known way past ePHY is suppression, which the criteria
forbid.**

## 1 — Can the tree produce a compliant build?

YES mechanically (the pipeline works; a no-nop source build preserves every
check) — **but it will not reach SIM** (the first-flash verdict). Compliant
AND SIM-reaching = not achievable now.

## 2 — The legitimate ePHY-init dependency

The vendor-supported configuration = the RF/MIPI calibration-table class
(`LTE_MIPI_INITIAL_CW` @0xF279AED0, `LTE_MIPI_SLEEP_CW` @0xF2794480,
`LTE_MIPI_ASM_ISOLATION_DATA` @0xF27A8380 + EL52_001/EL31_000) — currently
zeroed/terminated in this unit. **The missing dependency = a healthy
same-variant reference pair** (the Round-15 spec: the same model/RF variant
1506V24P59/schema/firmware family) — unavailable (the W1 equipment verdict).

## 3 — Mandatory vs experimental/workaround

- MANDATORY product functionality: the EVFIX Band-1 table family + the SIM
  helper set (the custom behavior the project requires).
- WORKAROUNDS (not compliant, not required): the ephy nop sweep; the r-series
  img patches (stack sizes / the reporter-nop — all failed to fix 521); the
  diagnostic builds. None may enter a compliant release.

## 4–5 — The contracts and the correction (unchanged from V5)

Verified: the re-entry defect and its three-layer evidence; the refcounted
buffer ownership; the fire-and-forget l4c with the file-index identity; no
cancellation API. The correction (busy/outstanding guards + the balanced
free + the per-entry card check) preserves the ordinary SIM flow, the
resolver mappings, error propagation, and legitimate retries — validated in
the host model, five independent review rounds, all assertions passing.
Remaining assumptions: the cnf identity-field attribution, the post-reset
queue semantics, the compiled behavior.

## 6 — Packaging and verification requirements

The MOLY make flow + the established pack (the 64-B header + the payload +
the 236-B tail) with the readback/hash verification — all proven. The modem
image is NOT signature-verified by the platform (the boot bypass accepts it)
— so "firmware verification" = OUR hash/readback chain only.

## 7 — The decision-ready release assessment

| Item | Status |
|---|---|
| Confirmed COMPLIANT build route | **NONE within the deadline** (compliant ⇒ ePHY-fatal pre-SIM; SIM-reaching ⇒ non-compliant suppression) |
| Missing vendor dependencies | the healthy same-variant RF reference pair (the calibration-table class) |
| Remaining engineering uncertainties | the V5 assumption table (the cnf identity, the queue flush, the compiled behavior) |
| Required authorization | none would unblock it — the blocker is DATA, not authorization |
| Engineering/validation time | a compliant build = 3–5 h to produce AND would fail its own acceptance (the ePHY fatal); no estimate is a guaranteed delivery |
| Exact release blockers | (1) the RF-data defect behind the ePHY assert; (2) consequently no SIM-reaching compliant custom image exists |
| Contingency | Route C (the stock service recovery — inputs staged, ~30 min, the #13-proven pairing) + the archived source-level record (the defect, the correction design, the host evidence, the provenance manifest) |

## GO / NO-GO

**NO-GO for a compliant source build within the current deadline.** The
honest path to a future compliant release: obtain the healthy reference
pair → correct the RF/MIPI tables (the legitimate ePHY fix) → build with ALL
checks active → the re-entry correction → the device acceptance. That path
is OPEN but not completable now (the equipment verdict).

Stock recovery (Route C) remains the service contingency, per the owner's
framing; the rollback (r15 `ee3a6fc0…`) stays verified and untouched.
