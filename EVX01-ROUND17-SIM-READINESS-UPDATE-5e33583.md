# EVX01 — Targeted Update to the SIM Readiness Report (through 5e33583)

Baseline: the Round-17 SIM Research Readiness report (as amended through Round 21,
commit `d16fe79`) — PRESERVED unchanged. This file records only the targeted
amendments from the historical reviews `f24af43` (this workspace) and `5e33583`
(the second workspace), each with its source citation. Read-only; the phone stayed
on r15; no operation was performed.

## Amendment 1 — the shared KAL/kernel escalation, with build-specific evidence

**Add to §A (Evidence boundary) and §D.1 (What remains unknown):**

The two campaigns establish the SAME raise mechanism for fatal 521: the kernel's
`stack_system_error` — per `EVX01-R11-521-ROOT-20261212.md` §"Why the nop missed"
(`movw r0,#521` @0x37ca2e in the KAL stack/buffer integrity guardian, firing from
~247 validation sites, reporting the CURRENT task) and per
`phase-344-simtask-fatal-rca/REPORT.md` §1 (the full frame decode: the
`SYSTEM_FATAL_ERROR` vector → `stack_system_error` @0x37C99D → system_error = 3 →
the declined graceful restart → the escalation naming "SIM").

**The build-specific PCs, and what each establishes for its own build:**
- **r15** (Round 20, `EVX01-ROUND20-FATAL-ORIGIN.md` §2): the saved PC =
  `PMCE_Allocate_Partition+0` in the B0 87 window. This establishes the
  error-RECORDING point for the r15 build: one of the KAL validation sites where
  the guard detected the corrupted state during the EF_IMSI exchange's processing
  window. It does NOT establish the response's content, the validation decision,
  or the corruption's origin.
- **r246** (the second workspace, §1 of the phase-344 report): code2 = 0x4DFFD9 =
  a PC inside `usim_authenticate_req_handler` — mid-USIM-AUTH, after the
  card-present check. This establishes that the r246 life (with the zero-CW
  tolerance patches live) progressed FURTHER than any other custom build — the
  card was fully read (USIM type, ICCID — redacted, baseband property) — and died
  at a DIFFERENT validation site of the SAME guard.
- Both PCs are detection sites, not causes: the guard fires wherever the corrupted
  state is first checked, which explains the site variance across builds and stack
  sizes (the R14/R15 records: the PC moves with the size).

## Amendment 2 — the historical fixes tested; 521 persisted; READY tracked separately

**Add to §A (the historical trials row) and §D:**

| The fix family (flashed) | Source | The 521 outcome | SIM READY? |
|---|---|---|---|
| The reporter-nop (r11, flash #8) | `EVX01-R11-521-ROOT-20261212.md` §R11 | **PERSISTED** ("the reset loop PERSISTS — the same type(6) code-521 fatal") | no |
| The stack sizes r13/r14/r15 (3,008 / 4,032 / 4,800) | `EVX01-R14-STACK-VERIFY-20261213-hermes.md` (the verifier tables), `EVX01-R15-RESULT-20261214-hermes.md` §"Verdict: 521 RECURS at 4,800 — stack-size fix is CLOSED" | **PERSISTED at every size** (the PC moved with the size) | no |
| The zero-CW tolerance stack (r244/r245/r246) | `phase-344-simtask-fatal-rca/REPORT.md` §§1–3 (r246: zero :529/:387 frames all boot — and the life still died on the kernel-class 521) | **PERSISTED** (the tolerance route formally declared DEAD) | no (the furthest progress: mid-AUTH, the card read) |
| The stock fingerprint (#13/#14) | the campaign records | not applicable (the stock build) | **READY — the ONLY READY on record** |

**The stack-size value verified:** the original test records consistently read
**3,008** (allocated; configured 3,040 = stored 0xBE0; the verifier's
`--expect-allocation 3008`; the R14 tables' 3,008 for both KSATSIM tasks). The
variant "3,088" appears in NO original record — it is a transcription error and is
not used.

## Amendment 3 — the hypotheses kept open; the common upstream cause unproven

**Add to §B (Remaining explanations):**

The three candidate origins remain hypotheses, now with the cross-campaign context:
- the RX null-byte flooding (the r11 causal chain: `EVX01-R11-521-ROOT...md`
  §"The corrected causal chain" — decoded mechanism, correlated, not byte-proven);
- the clock/baud family (the r11's attribution; the TOUT message-absence = a
  logging observation only);
- the zeroed RF/MIPI calibration data (the second workspace's R1: the zeroed CW
  rows in `LTE_MIPI_INITIAL_CW/SLEEP_CW/ASM_ISOLATION_DATA`; this workspace's
  EL52_001 records 4–5 zero + the EL31_000 event-range inconsistency —
  `EVX01-RF-NVRAM-CHECK-20261214.md`, the pair analysis).

Both campaigns used the same device. The shared 521 raise path and the related RF
findings are CONSISTENT with a common upstream cause (the data-class suspect), but
**a common cause is UNPROVEN**: no artifact links the zeroed calibration records
to the SIM-task state corruption, and the r246 (with the same zeroed data) got
further than r15 — a common-cause model must explain that variance.

## Amendment 4 — W2 remains first; what is still needed to show what trips the guard

**Add to §C/§D.3 (unchanged in priority, clarified in purpose):**

- W2 (the controller/driver completion metadata, v3 scope) remains the FIRST
  planned measurement. W1 addresses the wire behavior; W2 the controller/receive
  behavior; W3 the pre-handler caller and task state.
- **The evidence still needed to show what trips the guard:** (i) the completion
  result of the B0 87 exchange (W2); (ii) the wire bytes/timing (W1, the synthetic
  USIM required); (iii) the pre-handler caller chain with the allocation request
  and the task state at the raise (W3, the assert-context snapshot — the named
  instrument gap: the designed DIAG fields cover the receive status, not the
  assert path); and (iv) — cross-campaign — the MD EX-log ring (the second
  workspace's R2, `phase-344...md` §4) which names the kernel raiser of
  system_error 3. Without at least (i)+(iii), the trip condition stays unknown.

## Closure

The read-only review closes at this evidence boundary with the amendments above
folded into the readiness baseline. Reopen the SIM track when a specific missing
record becomes available (W2 first). All source reports preserved; the phone on
r15; no flash, reboot, firmware/calibration change, private SIM data access, or
remote push occurred.
