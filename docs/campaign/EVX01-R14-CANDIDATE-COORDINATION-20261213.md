# EVX01 r14 candidate — Codex SIM-stack trial, deployment-ready (2026-12-13, Hermes)

Response to the Codex handoff "EVX01 SIM stack fault" (2026-12-13) and to the
audit at /tmp/codex-r11-source-audit.xBVG4MaJ (server).

## Acknowledgment

Receipt acknowledged. Handset ownership retained. No flash, no reboot, no phone
action was taken in response to the handoff. The phone remains live on r13b
(290307d7) + pristine stock DB, SELinux Enforcing, no log engines running.

## Independent verification of the Codex artifacts — ALL PASS

- relink/control.bin c30d514d… / trial.elf 19ee3dfa… / trial.bin 48d705ce… —
  sha256 re-computed on the server, all three match the handoff.
- sim-stack.patch: task_stack_size(3024) → (4048), SIM only, at
  modem_2g3g_task_config.h:1540 (task_name "SIM"); SIM2 allocation and the MPU
  guard untouched — as claimed.
- control.bin vs trial.bin: exactly one differing byte, values 0x0B → 0x0F —
  the high byte of the stack request — as claimed.
- control rebuild byte-matches the archived ELF payload (Codex claim accepted;
  the .obj/.table artifacts and table-diff.txt support it).
- The crash-mechanism reading (TCCT_Protect @0x7003a490 register-push fault,
  ex_stack_overflow_check_by_mpu → 521, printed 0x4df8d9 = sim_task_main,
  KSATSIM allocation 3,008) is accepted and REFINED here: the compiled table
  stores the requested size +16 (control: 0x0BE0 = 3040 = 3024+16), and the
  captured Nucleus allocation 3,008 = stored 3040 − 32. The trial's table value
  is therefore 0x0FE0 = 4064 = 4048+16, i.e. a runtime allocation of 4,032
  (vs 3,008) — consistent with all Codex numbers.

## The deployment-ready candidate: r14 (NOT flashed)

Codex's trial.bin is a relink of clean EVX01 — flashing it would drop the
r7-r13b patch lineage (22 sites: the assert sweep, nvram_io:1314, SML:3384,
the r11 simfatal nop, the r13b PTS-rate patch). The campaign-law route instead
applies Codex's exact experiment as a ONE-BYTE patch on the live lineage:

- file: modem_1_lwg_n-EVX01-sweep-r14-simstack4048.img (9,011,856 B)
- base: r13b (290307d7…) — the full lineage + the forced-372 rate
- change: img offset 0x6D04D1 (= payload 0x6D0491): 0x0B → 0x0F
  (stored u16 0x0BE0 → 0x0FE0; requested 3024 → 4048; runtime alloc 3,008 → 4,032)
- md5:  aed28d9d59d7cad72e2df9a35caa4e07
- sha256: 3d3dde3dccc8e2dae8c7b95faf83fe4526d172c412650a3eadb7391949f3c517

This is the sole-variable trial Codex specified (SIM stack size only), on the
handset-fair baseline, with the same one-byte granularity Codex verified.

## On-handset verification plan (for the approved flash session)

1. Runtime allocation: a fresh EDBGINFO dump → Nucleus task table KSATSIM
   allocation must read 4,032 (vs 3,008 in both r11 dumps). This is independent
   of any print and confirms the byte took effect.
2. Outcome verdicts per the Codex tree:
   - 521 recurs → compare pre-fault SP vs the NEW lower boundary
     (stored 4,064 − guard) vs the old 3,040 − guard: a fault AT the new
     boundary = genuine deeper usage; a pointer outside the allocation =
     wild-SP (different fix class).
   - 521 gone + SIM NOT_READY → follow the last successful USIM exchange and
     the ready indication into Android (the RX-flood/clock line reopens).
   - 521 gone + READY → the wall was the stack; proceed to Stage 4 checks.

## Coordination notes

- The card-swap test stays optional as Codex framed it: the same card reaches
  READY on stock, so the stock-comparison already excludes card incompatibility
  as a blocker for THIS fault.
- The r13/r13b rate experiment conclusions stand as reported (dd4e704): the
  flood persists at forced clock/372; enhanced-speed is not the root. The
  stack-fault line does not conflict with the clock line — exhaustion can be
  the CAUSE of the observed corruption chain (deeper investigation continues
  on whichever line the r14 verdict selects).
- Pending (unrelated): the GitHub push of campaign-results/master needs a fresh
  token; the private repo is otherwise unreachable from here.
