# EVX01 — Historical Review: Was Assert 521 Already Solved? (2026-12-14)

Read-only. The anchors searched: 521, 0x209, PMCE_Allocate_Partition, r15_inner,
usim_initialization, msg_send, KSATSIM, watermark, B0 87 — across the local reports
(98 matches / 33 files) and the Git history.

## The findings (per occurrence, with the source and build)

| # | The occurrence / finding | Source | Build |
|---|---|---|---|
| 1 | **A fix WAS flashed and TESTED: the SIM_StartFaltalReport call nop** (the 4-B nop @img 0x10e3c0; flash #8; md5 dd2a931b…). **VERDICT: the reset loop PERSISTS — the same type(6) code-521 fatal.** The nop was live (sha256-verified) but the fatal reaches the modem through a different path. | `EVX01-R11-521-ROOT-20261212.md` | r11 |
| 2 | **The 521's RAISE SITE was decoded: `stack_system_error` @0x37CA2E** — the KAL stack/buffer integrity guardian; `movw r0,#521` fires from ~247 KAL validation sites (kal_adm_free, the buffers, the msg queues, the stacks) whenever the corruption is detected, reporting the CURRENT task (SIM) + its entry. | `EVX01-R11-521-ROOT-20261212.md` | r11 |
| 3 | **The r11 corrected causal chain:** the card answers (ATR OK) → the RX FIFO floods null bytes (the clock/baud corruption) → the error/watchdog paths run in the SIM task → **the stack/buffer corruption in the SIM task's context** → the KAL stack_system_error(521) → the type(6) fatal → the MD reset → the loop. | `EVX01-R11-521-ROOT-20261212.md` | r11 |
| 4 | **The second fix family TESTED and CLOSED: the stack sizes 3,008 / 4,032 / 4,800 — "521 RECURS at 4,800 — stack-size fix is CLOSED."** The fault PC MOVES with the size (TCCT_Protect → serialize_trace_data → PMCE_Allocate_Partition); the sentinel intact = the MPU stopped the write at the boundary — the 521 surfaces as `ex_stack_overflow_check_by_mpu` instead of the silent corruption. | `EVX01-R14-STACK-VERIFY-20261213-hermes.md`, `EVX01-R15-RESULT-20261214-hermes.md` | r13/r14/r15 |
| 5 | The occurrences census: r15+card1 = 2,497 storms + 1 fatal; card2 = 2,216 + 1 fatal; no-card = 0; the r16d_a trace (the r15 build) = the fatal @line 44,861 after `B0 87 00 09`; the stock fingerprint = **0 storms, READY, registered**. | `EVX01-CARD2-TEST-20261214.md`, `EVX01-NOSIM-TEST-20261214.md`, `EVX01-STOCKFINGERPRINT-20261214.md`, `EVX01-ROUND19-RESET-ORIGIN.md` | r15 / stock |
| 6 | The r15_inner analysis: the deepest recovered frame = `usim_initialization → msg_send6/msg_send/do_send_msg`; the "5× nested startup cascade"; the watermark/ghost-frame hypothesis (the dump machinery contaminating the KSATSIM watermark) = UNCONFIRMED. | the r15-era inner-frame analysis (this session's archive) | r15 |

## The answers

1. **The same failure?** YES — every occurrence (the r10–r12 era, the stack tests,
   card1/card2, and the Round-19 `B0 87 → 521` in the r15 trace) is the SAME class:
   the type(6) code-521 raised by the KAL `stack_system_error` guard in the SIM
   task's context.
2. **What the evidence established:** the RAISE SITE (the KAL guard, r11), the
   TRIGGER CLASS (the stack/buffer corruption in the SIM task, per the r11 decoded
   chain), and the error-recording point (the Round-20 PC = `PMCE_Allocate_Partition`,
   which is one of the ~247 KAL validation sites where the guard DETECTED the
   corruption). **What was never established: the corruption's ORIGIN** (the r11
   chain attributes it to the RX null-byte flood — a decoded-mechanism-plus-
   correlation chain, not a proven per-byte link).
3. **The fixes tested:** TWO families, both FAILED to stop the 521:
   - the reporter-nop (r11): the loop persisted;
   - the stack sizes (r13/r14/r15): "521 RECURS at 4,800 — CLOSED."
   **SIM READY was NEVER reached on any custom build** — only the stock fingerprint
   reached READY (and that is a build swap, not a fix of r15).

## The readiness-report corrections

- Quote (Round 20, the closing): *"it does NOT yet identify the trigger state that
  led there, nor the response's role."*
  **Corrected wording:** "The r11-era decode (2026-12-12) already identified the
  raise site — the KAL `stack_system_error` guard (0x37CA2E) — and the trigger
  class: the stack/buffer corruption detected in the SIM task's context; the
  Round-20 PC (`PMCE_Allocate_Partition+0`) is one of the ~247 KAL validation
  sites where the guard fired. What remains unidentified is the corruption's
  origin (the r11 chain attributes it to the RX null-byte flood — the clock/baud
  family — which is the r11 hypothesis, decoded in mechanism but not
  byte-proven). No tested fix has stopped the 521 (the r11 reporter-nop and the
  r13–r15 stack sizes both persisted); SIM READY has never been reached on a
  custom build."
- Round 21's experiment design remains VALID and unchanged: W1/W2 (the wire and
  the driver's receive/validation state) are precisely the witnesses that would
  prove or refute the r11 flood→corruption link; W3 (the pre-handler context)
  would confirm which KAL validation site and what allocation state fired.
  The only addition: the r11 history strengthens the W2 priority (the flood's
  per-exchange evidence is the r11 chain's missing link).

## The unverified remainder

- The flood→corruption link (the r11 chain's middle arrows) = correlated, not
  byte-proven.
- The watermark/ghost-frame hypothesis = unconfirmed.
- The corruption's physical origin (the clock/baud vs another source) = open —
  the same gap the Round-21 W1/W2 target.
