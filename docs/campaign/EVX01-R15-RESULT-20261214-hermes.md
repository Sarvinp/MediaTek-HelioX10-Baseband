# r15 result — stack-size fix CLOSED; the fault follows the allocation (2026-12-13/14, Hermes)

Flash #12: r15 (modem_1_lwg_n-EVX01-sweep-r15-simstack4832.img, md5
b7c813b3864513b2e486a139a5665e82) = r14 + one byte: SIM task stack request
raised again (stored u16 0x0FE0 → 0x12E0 = 4832; expected runtime allocation
4,800). On-device site verification pre/post-flash: 0x12 ✓. Boot: modem UP
(md1:4/3/3), SIM `NOT_READY` — unchanged.

## Verdict: 521 RECURS at 4,800 — stack-size fix is CLOSED

Fresh EDBGINFO dump (94,226,959 B) read via the verifier:

- KSATSIM **configured 4,832, allocated 4,800** — the r15 byte took effect.
- saved_error_reason 4; **saved_error_pc 0x004813B0** =
  **`PMCE_Allocate_Partition+0x0`** — the function's first instruction:
  `push {r4,r5,r6,lr}`.

Three stack sizes, three fault sites, one invariant:

| build | allocation | fault site (all = function-entry push) | free at fault |
|---|---|---|---|
| r11 | 3,008 | TCCT_Protect+0x0 | ~88 B (97.1% used) |
| r14 | 4,032 | serialize_trace_data+0x0 | ~60 B (98.5% used) |
| r15 | 4,800 | PMCE_Allocate_Partition+0x0 | ~60 B (98.8% used) |

The fault lands wherever the SP crosses the guard; the crossing follows the
allocation. **No stack size fixes this** — the descent scales with the space
given. Also confirmed from the capture: the runtime build identity (EVX01,
BuildTime 2026/12/03 17:18) and that the `[EXC]` storm cadence is unchanged
(2,497 windows vs 2,112/2,512 prior).

## Honest interpretation — and what remains proven

- PROVEN: the fatal is a register-push crossing the SIM task's stack guard;
  the guard (MPU) stops the write (sentinel `STACKEND` intact in every dump);
  the usage always reads ~allocation−60.
- NOT separable from the saved dumps: whether that usage is (a) genuine
  unbounded task-depth (runaway recursion in the flood-driven command cascade)
  or (b) largely the exception/dump machinery running on the task's own stack
  (its footprint scales with what it walks) — the exception handler
  contaminates the watermark. Both readings agree the driver is the **flood**:
  without the RX corruption there is no error cascade, no re-entry, and stock
  runs the identical card and cascade cleanly at the same 3,008-byte stack.
- The recursion cycle named from the r14 dump stands as evidence of the
  cascade: `DclSIM_Control → L1sim_Cmd_All → Sim_Cmd_All → sim_driver_cmd_api
  → sim_select / sim_read_service_table / sim_get_ps_info`, with
  `PMC_Deallocate/Allocate_Partition` and `kal_release_buffer` per cycle —
  and the r15 fault site (`PMCE_Allocate`) is that same cycle's allocation
  step.

## Consequence: the fork is now forced

Two sizes down (+1 KiB, +1.8 KiB), same fatal. The remaining moves:

1. **USER (zero flash, decisive): the SIM swap** on the live r15. Different
   card still floods → environment (SIM clock) certain. Clean → card quirk.
2. **Agent: the SIM-controller clock comparison** stock vs EVX01 (clock-tree
   init path, static + any runtime captures). Target: a data-side clock repair.
3. Optional speculative r16: an anti-recursion patch at the named cycle —
   deferred until (1)/(2) resolve, since the flood drives the cascade and a
   nesting guard alone leaves the modem RX-broken.

State: phone LIVE on r15 + stock DB; Enforcing restored; no engines running;
rollbacks staged (r11 + r13b). Artifacts: r14-capture/r15_session1.muxraw
(5,530,050 B), r15_dump.bin (94,226,959 B). No subscriber identifiers read.
