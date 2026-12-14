# EVX01 — Round 21: Experiment Design for the 521 Origin (2026-12-14)

Continue from `2478ff5`. Design-only: no flash, no reboot, no firmware/NVRAM change,
no real SIM data access. The phone stays on r15.

## 1. The actual capability inventory

| Capability | Available? | The tool/access | Consequence if unavailable |
|---|---|---|---|
| A same-variant lab device (himaruhl, RF 1506V24P59) | **NOT confirmed** — only the target device exists in the project | a donor device (the user's action; the same requirement as the calibration pair) | the stock-vs-r15 same-slot A/B on separate hardware = impossible; the A/B must reuse the single target (sequential, not simultaneous) |
| A synthetic USIM | **NOT confirmed** (a dummy card was specified in the campaign law but none is in hand) | a programmable/test USIM with synthetic credentials | without it, the raw response-payload logging is forbidden → the wire-level content witness is limited to the harness's own capture, and the EF_IMSI payload must stay unlogged on the live card |
| An independent SIM-signal capture (the wire witness) | **NOT available** (no logic analyzer/scope in the project) | a bench logic analyzer with the ISO7816 timing resolution on the SIM pads | the true wire content/timing = unmeasurable → the RX outcome can only be judged from the modem's own internal records |
| The legal pre-handler task-state record | **PARTIAL**: (a) the offline deeper stack walk on the existing dumps (the earlier r15_inner analysis reached `usim_initialization → msg_send`; the full PMCE caller chain = walkable offline, effort-limited); (b) the instrumented assert-context dump (a firmware change requiring the user's flash approval) | (a) the existing dumps + the frame-walk tooling; (b) an approved build | without (b), the pre-handler state at the 521 = recoverable only up to the depth the existing dumps allow — the final allocation-request parameters may remain unrecovered |

## 2. The comparable attempt (defined in advance)

- **Setup:** the single target device, ONE SIM slot, ONE test profile: the test USIM
  (synthetic) in the slot; the modem images flashed in sequence — first the stock
  fingerprint (the reference), then r15 (the problem state) — with the verified
  rollback between them (the campaign's standard procedure).
- **The reproduction criterion (written in advance):** the problem state is
  "reproduced" if and only if, with the test USIM, the r15 image shows the
  `B0 87 00 09` command followed within the command-processing window by the fatal
  0x209 (the 521) and the subsequent reboot — the same event chain as the live-card
  trace (lines 44844→44861→46872 of r16d_a). **If the test card does not reproduce
  it, the result is recorded as "not reproduced" and nothing further is inferred.**
- The stock reference run must show the in-session continuation (b0 86/b0 92) —
  recorded, not assumed.

## 3. The three witnesses, bound to one attempt on a common time base

The common time base = the mdlog frame counter synchronized to the analyzer's
trigger (the analyzer armed on the SIM RST edge; the mdlog time-stamped frames) —
both recorded into one timeline file per attempt.

| Witness | What it records | The tool | Validity condition |
|---|---|---|---|
| W1 (the wire) | the response bytes, length, and timing at the `B0 87 00 09` exchange | the logic analyzer on the SIM pads | requires the analyzer + the test USIM (the live card's payload = forbidden) |
| W2 (the controller/driver) | the receive length/status/result: rcvSize, recDataLen, SW1/SW2, Error, TOUT, BRR + the interrupt status (the HISR value) | the mdlog trace (the CMD/HISR prints) + the DIAG fields if the approved instrumented build runs | the print set must include the exchange-completion fields (the v3-class design with the uncovered-returns fix) |
| W3 (the pre-521 task context) | the call that reached PMCE just before the 521: the caller chain + the allocation request parameters | the assert-context dump: the exception handler modified to snapshot the task's frame BEFORE the handler chain overwrites it | **the validity check for "pre-handler":** the snapshot is taken at the FIRST instruction of the assert path (before `tst_system_assertion_handler` runs), addressed BELOW the saved SP of the handler chain — i.e., the captured SP must be < 0xF276E118-class values (the handler frames) and the captured LR must symbolize into the SIM-task's exchange path, not into `kal_assert_trace`/`dhl_*`. A frame failing this check = handler contamination = invalid |

**The routing table:**

| The outcome (W1/W2/W3) | The next troubleshooting path |
|---|---|
| W1 corrupt/short + W2 error flags | the receive-side fault → the clock/controller track (the TOUT family) |
| W1 clean + W2 validation error | the driver-decision fault → the branch-input analysis in the driver source |
| W1 clean + W2 clean + W3 shows the allocation request from the exchange path | the response-triggered cascade → instrument the allocation path |
| W1 clean + W2 clean + W3 shows the allocation unrelated to the exchange | **the two-faults hypothesis** — the 521 cascade is independent; the EF_IMSI timing = proximity |
| no reproduction with the test USIM | the live-card interaction = a factor → the card-dependent track (closed earlier at the storm level, reopened at the content level) |

## 4. The executive decision

- **The first measurement:** W2 — the exchange-completion metadata (the receive
  length/status/result) at the `B0 87 00 09` command in the problem state, captured
  by the existing mdlog print set extended with the designed DIAG fields.
  **Tool required:** the approved instrumented build (the v3-class instrument with
  the uncovered-returns fix) + the standard capture loop — both already designed;
  the build exists (the v3 image, md5 5ab31b75…) but its runtime = unmeasured, and
  the v3b/v4 additions that crashed are NOT part of this proposal (the v3 scope
  only).
  **Expected output:** per-exchange lines `[SIM_DRV]DIAG: exp= act= SW= err= tout=
  brr= …` around the EF_IMSI read — deciding between the receive-fault and the
  driver-decision paths WITHOUT any wire access.
- **What the currently-available subset answers:** W2 alone (the trace-level
  metadata) answers "did the driver see a complete, clean response?" — routing
  between the receive and the driver paths. **What remains open without W1/W3:**
  the true wire content (needs the analyzer + the test USIM) and the pre-handler
  allocation context (needs the approved assert-context instrumentation) — the
  two-faults hypothesis stays undecided until W3 exists.
- A new build by itself is not this round's output: the output is THIS design, its
  validity conditions, and the decision that **W2 is the first authorized
  measurement to request** (one flash, the v3 scope, the user's approval), with W3
  specified for the subsequent approval if W2 turns out clean.
