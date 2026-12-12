# r14 handset result — verdict + mechanism (2026-12-13/14, Hermes)

Dispatch: run the r14 test on a supported path, confirm 4,032-byte KSATSIM
allocation, check fatal 521 / SIM READY / registration / stable service.
Read-only analysis only (no flash authorization was in scope at dispatch time;
see the deployment note — the r14 flash WAS subsequently executed under the
user's "go" on the existing htcfix6 chain, the campaign's standard route).

## Deployment + runtime identity (confirmed)

- r14 flashed (one file-replace; site byte 0x6D04D1 = 0x0F verified on-device
  pre-reboot and re-read post-boot). Modem UP (`md1:4/3/3`).
- Runtime build identity from the capture's fatal banner: Product
  `LR9.W1423.MD.LWTG.MP LCSH6795_LWT_L`, `MOLY.LR9.W1423.MD.LWTG.MP.EVX01`,
  BuildTime `2026/12/03 17:18` — the EVX01 lineage, as intended.
- SIM: `NOT_READY` throughout. No registration, no service.

## Verdict 1 — the stack byte TOOK EFFECT

Fresh EDBGINFO dump (94,226,959 B) run through
`read_evx01_sim_stack.py --expect-allocation 4032`:

- KSATSIM: **configured 4,064, allocated 4,032 — match.**
- The 4,032-byte runtime allocation is confirmed from the handset, independent
  of any print.

## Verdict 2 — fatal 521 RECURS, and the fault MOVED

- `[EXC][L1DMA]` storms persist: **2,112 windows** (r13b: 2,512; r11: 2,508).
- Fatal `0x209` on the SIM task present in the capture text.
- **The saved fault PC changed**: 0x7003A490 (`TCCT_Protect` push, r11/r13/r13b)
  → **0x115F58 = `serialize_trace_data`+0x0** (the DHL trace serializer entry,
  `push.w {r3-r8,r10,lr}` = 32 B). The +1 KiB relieved the old boundary and the
  fault moved with the stack limit.

## Verdict 3 — the new bounds vs the pre-fault SP: UNBOUNDED DESCENT

KSATSIM watermark on r14 (from the same dump):

| build | allocation | used at fault | free | fault at |
|---|---|---|---|---|
| r11 | 3,008 | 2,920 (97.1%) | 88 B | TCCT_Protect 28 B push |
| **r14** | **4,032** | **3,972 (98.5%)** | **60 B** | serialize_trace_data 32 B push |

The used depth **equals allocation − ~60 bytes in both trials**: the SIM task's
stack pointer walks to the guard zone regardless of the stack size. This is
**not a fixed deep workload** — it is unbounded descent. The +1 KiB merely
moved the boundary 1 KiB lower; the descent followed it.

## The mechanism — the recursion cycle is NAMED

Scanning the captured KSATSIM stack for repeated code addresses finds a
**repeating ~13-frame cycle ×5 nested** on the stack:

```
DclSIM_Control+0x61 → L1sim_Cmd_All+0x1/+0x17 → Sim_Cmd_All+0x11b
  → sim_driver_cmd_api+0x1b → sim_al_select_id+0xbb / sim_select+0x14d
  / sim_read_service_table+0x41 / sim_get_ps_info+0xa3
  (+ PMC_Deallocate_Partition+0x41, kal_release_buffer+0xa9 per cycle)
```

i.e. **the AP-side SIM command path is re-entered 5 times, nested**, on the SIM
task's stack. Each nested command processing costs ~600-800 B of frames; five
nested cycles ≈ the entire stack; the next frame (the trace serializer that
logs the error) crosses the guard. The +1 KiB buys exactly one more nesting
level — it can never fix an unbounded nesting depth.

SIM task context note: the deepest-used frames include `sim_get_ps_info` — the
same function the R124/R125 rounds flagged for the poisoned-handle class
(abort 0x70038F60). The saved null-byte counters remain zero in the r14 dump.

## Consequences for the fix class

- **Stack size is closed as a fix**: any stack size loses to unbounded nesting.
- The defect is the **nesting itself**: SIM commands are being processed
  re-entrantly (HISR pre-emption starting a new command while one is in
  flight) instead of draining serially at task level, driven by the null-flood
  keeping the command stream hot. Stock tolerates the same card without this
  storm, so the nesting driver is still the rebuild environment.
- Fix candidates, in order: (1) stop the flood upstream (SIM clock line),
  (2) command back-pressure / serialization at the SIM task boundary
  (queue, don't nest) — the newer-MOLY null-byte workaround class,
  (3) guard the specific re-entry site once the pre-emption path is mapped.

## State

- Phone LIVE on r14 (aed28d9d) + stock DB; modem UP; SIM NOT_READY; SELinux
  Enforcing restored; capture loop finished cleanly; rollback (r11, r13b both
  staged/verifiable) unchanged.
- Artifacts: r14-capture/r14_session1.muxraw (5,064,956 B), r14_dump.bin
  (94,226,959 B — KSATSIM alloc 4,032 verified from it), r14_s1_text.txt.
- No subscriber identifiers read or copied.

## Next blocker

None for the analysis. The next handset-relevant step (r15: the nesting-break
patch at the identified cycle, or the SIM-clock comparison) needs a new
decision from the campaign owner after this report.
