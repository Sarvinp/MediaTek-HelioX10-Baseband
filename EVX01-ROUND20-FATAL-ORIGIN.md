# EVX01 — Round 20: The Internal Origin of the Fatal 521 in r15 (2026-12-14)

Continue from `590898f`. Read-only; the phone stayed on r15.

## 1. The capture-dump linkage to one event

- The trace: `r16d_a.muxraw` (sha256 5075df6283db6444, 6,839,332 B) — the session
  `MDLog1_2026_1213_221958`, containing the first `B0 87 00 09` (line 44,844) and
  the `Fatal Error (0x209, 0x4df8d9)` (line 44,861).
- The dump: `f15_ref.bin` (= `MDLog1_2026_1213_221938.bin`, sha256 27929fd9cda99cac,
  94,226,959 B) — **the same session folder**, captured 22:21.
- The linkage witness = the session identity (one folder, one mdlog instance, the
  EE dump written at the crash). ROM equality (r15) fixes the build; the session
  folder fixes the event. **Attribution quality: inferred (session-level), not a
  per-event marker.** The dump findings below are therefore reported under this
  session attribution.

## 2. The error-recording point

- The banner caller `0x4DF8D9` = the SIM task entry (the task context), separate
  from the saved PC.
- From the dump (the verified r15 layout):
  - `saved_error_reason = 0x4`, `saved_error_pc = 0x004813B0`
    = **`PMCE_Allocate_Partition + 0x0`** (the symbolization confirmed), `SP =
    0xF276E118`.
  - The KSATSIM task row: configured 4,832 / allocated 4,800 (the r15 parity),
    read via the established task-table path — the dump's task state is valid.
- **The stack at the saved SP decodes to the ASSERT-HANDLER CHAIN, not the
  caller of the allocation:**
  - `[sp+0x00] = 0x00117FCB` = `dhl_output_exception_diagnosis_info + 0x77`
  - `[sp+0x18] = 0x00119637` = `kal_assert_trace + 0x2b`
  - `[sp+0x28] = 0x0011A385` = `tst_system_assertion_handler + 0x49`
- **The pre-handler frames (the actual caller chain of PMCE_Allocate_Partition —
  the SIM-task path) are NOT recovered from this frame.** The earlier era's
  innermost-frame analysis (r15_inner) reported `usim_initialization → msg_send`
  at the deepest recovered point; a full walk from the handler boundary inward was
  not repeated this round. The un-recovered part = everything between
  `tst_system_assertion_handler`'s frame and the allocation call inside the SIM
  task's exchange processing.

## 3. The three explanations, tested

**(a) An RX error was logged before the fatal.**
Supporting: `[DRV] SIM HISR int: 80` (line 44,849) and the 16-value hex/tick line
(44,852) — the receive-side activity within the command window.
Limiting: per the brief, these do not determine the response's result; no error
flag, no SW, no length is printed. **The missing loop: no RX outcome witness.**

**(b) The response reached the driver's validation and the error path fired.**
Supporting: the crash timing (12 lines after the command) is compatible with the
validation's aftermath; the caller = the SIM task.
Limiting: the saved PC points at the ALLOCATION (PMCE), not at any validation
code; no intermediate validation print exists. **The missing loop: the branch
input between the receive and the allocation.**

**(c) The error is recorded at the memory-allocation/stack boundary.**
Supporting: the saved PC = `PMCE_Allocate_Partition + 0x0` (the prologue!) — the
assert fired entering the allocation; the saved reason 0x4; the earlier
multi-size tests showed the PC MOVES with the stack size (the established
corruption-cascade family).
Limiting: the PC identifies WHERE it fired, not WHY; the response's role in
reaching that state remains open. **The missing loop: the caller chain and the
task state at the allocation call.**

## 4. The output for the next decision

- **The parent call of the error point was NOT recovered** (the frame at the saved
  SP = the handler chain; the pre-handler caller chain needs the deeper walk).
- **The single next observation proposed:** in one experimental attempt, with the
  test USIM, record simultaneously on a common time base: (i) the wire capture of
  the `B0 87 00 09` response (bytes/length/timing), (ii) the driver's
  response-validation state (rcvSize/recDataLen/SW1/SW2/Error — the v3 DIAG
  fields), and (iii) **the pre-handler task context at the 521** — the SIM-task's
  local state captured BEFORE the exception handler overwrites the visible frame
  (i.e., the caller chain of PMCE + the allocation request parameters). The named
  gap in the current DIAG design: it covers (ii) but not (iii).
- **The routing of each outcome:**
  - a corrupt/short response + the RX error flags → the receive-side path (a);
  - a clean response + the validation error → the driver-decision path (b);
  - a clean response + no validation error + the allocation-state crash → (c):
    the 521's cascade is the primary fault and the EF_IMSI timing is proximity,
    not cause (the two-faults hypothesis).

## The boundary of this round's result

The existing evidence locates the 521's RECORDING POINT (entering
`PMCE_Allocate_Partition`, in the SIM task, 12 lines after the EF_IMSI command,
inside the post-crash handler chain) — it does NOT yet identify the trigger state
that led there, nor the response's role. That boundary is where this round stops.
