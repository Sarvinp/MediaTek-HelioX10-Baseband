# EVX01 — Round 17: SIM Research Readiness & Evidence Gap Assessment (2026-12-14)

Continue from `344d71c`. Read-only; no device operation performed. This round
assesses the ORIGINAL SIM NOT_READY failure only (the RF regression is a separate
track).

## Phase A — The current evidence boundary

**Verified observations (direct/reproduced):**
- The stock fingerprint reaches SIM READY + registration on the same hardware/DB.
- The r15 build: NOT_READY; the first 42 APDU exchanges identical to stock; the
  divergence after `b0 87 00 09` (EF_IMSI read) with b0 86/b0 92 skipped and a
  re-select issued; the fatal kal_assert 521 after the re-selection loop.
- The card axis, the stack axis, the no-card axis, and the digital clock-gate axis
  are all CLOSED as explanations (the controlled tests).
- The r15-build trace shows zero SIM_STS_TOUT messages where the stock shows dozens
  (the message-absence fact only).

**Historical reports (not independently reproduced):** the v3 boot phases; the
storm/session counts; the v3 runtime = unmeasured throughout.

**Unconfirmed hypotheses:** the receive corruption; the controller-timing divergence
as a cause; the driver-state rejection; the KSATSIM watermark contamination.

**Unanswered original questions:**
1. What, at the byte level, did the divergent exchange return, and was it corrupted?
2. Why does the r15 driver take the re-select branch — a rejected invalid response
   or a state check divergence?
3. Why does the TOUT message never appear in the r15 trace — a real timing
   divergence or a logging-path difference?
4. What exactly exhausts into the 521 (the causal chain from the first divergence
   to the assert is inferred, not observed)?

**Unconsidered documentation:** none identified — the sanitized corpus (the trace
alignment, the clock diff, the card/no-SIM tests, the r15/16 reports, the Round 15/16
files) has been consumed across the rounds. The only unread material would be new
artifacts, which do not exist offline.

## Phase B — The remaining explanation categories

| Category | Supporting | Contradictory | Missing | The limit |
|---|---|---|---|---|
| **Receive-side communication failure** (the response corrupted on the wire) | the driver's re-selection right after the EF_IMSI read; the storm's card-traffic dependence; the TOUT-absence hint | no byte-level evidence of corruption; the stock passes on the same card | the response bytes/length/SW + the RX error flags | consistent but unproven |
| **Controller timing discrepancy** (the clock/TOUT mis-programmed at runtime) | zero TOUT messages in r15; the divergence sits late in the exchange sequence | the static clock-gate comparison = identical (13 functions); no timing measurement exists | a hardware-level SIM_CLK/IO timing capture | a plausible family, undistinguished from a logging difference |
| **Driver-state discrepancy** (a valid response rejected by a divergent check) | the identical static driver logic (the aligned comparisons) argues against it, but a state/input difference remains possible | the re-select behavior matches an invalid-response path | the driver's internal error/status values at the divergence | not excluded; no direct evidence |
| **Build/configuration incompatibility** | the fresh-link builds differ from stock in layout and config | the stock fingerprint = READY on the same DB; the r15 = the same driver family | a stock-vs-r15 runtime state diff at the same point | weakly supported only as a family-level statement |
| **Diagnostic observation limitation** (the prints mislead us) | the TOUT/1170 absence could be a logging-path artifact | the plumbing was verified in-binary by the user | an instrumented, validated runtime print | a caveat on all trace-based conclusions, not an explanation itself |

Temporal correlations (the divergence preceding the storm and the fatal) are
recorded as orderings, not causes.

## Phase C — Laboratory readiness requirements (for a qualified specialist)

**Equipment:** a logic analyzer/scope on the SIM interface (CLK/IO/RST, ≥ the
ISO7816 timing resolution), a bench power setup, the target device, a managed SIM
slot.
**Synthetic test environment:** an isolated setup with a dummy/programmable USIM
(synthetic IMSI/keys), NO live network dependency, and a controllable power/clock
sequence.
**Documentation needed:** the ISO7816-3/4 T=0 timing specs; the MOLY LR9.W1423
SIM-driver internals (the vendor source, already in-tree); this corpus (the trace
alignment + the Round 16 evidence-quality audit as the ground truth of what was
and was not observed).
**Privacy precautions:** no real subscriber identifiers, authentication material,
or live-card response payloads at any point; the raw EF_IMSI logging is lawful ONLY
against the synthetic card; all logs sanitized before storage.
**Reference materials:** the stock-fingerprint baseline captures (the READY-state
reference) and the r15 divergence trace; a healthy same-variant calibration pair
(for the separate RF track, only if that track is pursued).
**The distinguishing experiments (designs only, nothing executed):**
1. The simultaneous wire capture + the instrumented print during the EF_IMSI read —
   distinguishes the receive corruption (bad bytes on the wire) from the driver
   rejection (good bytes, bad decision).
2. The SIM_CLK timing capture over the first N exchanges, stock vs r15 — decides
   the timing family.
3. The driver-state dump at the divergence — decides the state-check family.

## Phase D — Decision report (the explicit answers)

1. **What remains unknown?** The byte-level content and validity of the divergent
   response; the driver's decision input; the TOUT-absence mechanism; the causal
   chain into the 521; the v3 runtime behavior (unmeasured).
2. **Which explanations remain consistent?** The receive-side corruption and the
   controller-timing divergence (both consistent, undistinguished); the
   driver-state rejection (weaker, not excluded); the build-family statement (too
   coarse to act on); the diagnostic limitation (a caveat, not a cause).
3. **Which missing evidence would distinguish them?** The response metadata
   (bytes/length/SW/RX flags), the SIM_CLK hardware timing, the driver-state dump —
   all three require either a validated instrumented build (a flash) or a
   laboratory capture.
4. **Is further offline analysis justified?** **No.** The offline corpus is
   exhausted: every remaining question is witness-limited, not analysis-limited
   (established in Rounds 15–16 and re-confirmed by this round's boundary audit).
   Further rounds without new artifacts would only re-state the register.
5. **Which questions require specialist laboratory investigation?** The wire-level
   and timing questions (the Phase C experiments 1–2); the payload-level validation
   (with the synthetic card); optionally the RF-track questions if pursued.
6. **Prerequisites and risks of future research?** The user's explicit flash
   approval (the instrumented build; the standard campaign risk profile with the
   verified rollback staged); the laboratory arrangement (the isolation + the
   synthetic credentials); the donor pair only for the RF track (read-only,
   consented, bounded — not "zero-risk"); the GitHub token for the push.

## Conclusion

**The offline evidence is exhausted.** The mission series that began with the
provenance correction is concluded: the evidence base is now consistent, every
conclusion carries its class, and the next step is experimental and gated on the
project owner's authorization. The phone remains on the stable r15 state.
