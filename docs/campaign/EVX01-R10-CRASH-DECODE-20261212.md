# EVX01 R10 + CRASH DECODE — the SIM "null byte issue" fatal chain (2026-12-12, Hermes)

Flash #7 (r10) + the first IDA-MCP-driven deep decode. Same TWRP in-place procedure,
sha256 verified EXACT pre/post, envelope untouched.

## R10 — SML factory-default patch (flash #7)

- Hypothesis under test (the skill's data-fix law): the r9 nop let the zeroed SML
  object propagate and a downstream consumer crashed on it. Fix: make sml_give copy
  NVRAM_EF_SML_DEFAULT (VA 0x74e0a0, 204 B, valid magic_head, all cats state=2 UNLOCK)
  instead of the zeroed LID buffer.
- Patch (8 bytes vs r9): @VA 0x6a4e9e `mov r1,r8` -> `ldr r1,[pc,#28]` (loads the
  literal); @VA 0x6a4eb8 `ldr r0,[pc,#0x24]` (dead assert arg) -> `b 0x6a4ec4`
  (skips the dead block so the literal is never executed); @VA 0x6a4ebc the literal
  0x0074e0a0 in the freed r9-nop space. md5 adaa4968ec0e212dac564efc58ebba6f,
  sha256 d76e901fc842fa9bf3f0692596dbada296b4c8b03f1c284c20819c2720a6ec10.
- VERDICT: crash UNCHANGED — identical fatal (below). **The SML data-quality
  theory is DEAD.** r10 stays live (harmless, and keeps the object valid).

## THE CRASH — fully decoded (was misread as "silent data abort")

Correction of the r9 verdict: grepping the FULL exception context (not just the
assert fields) shows every r9/r10 boot ALSO logs:

    exception type(6):Fatal error (task)
    fatal error code 1 = 521
    fatal error code 2 = 5109977 (0x4DF8D9 = sim_task_main entry, thumb)
    fatal error offender SIM
    ELM_status: de

The unfilled assert fields (F01CF8DF markers) misled the r9 "hardware fault" reading.
r8 had ZERO fatals — the SML assert was gating this path.

## The fatal chain (IDA + Hex-Rays, via the ida-gui MCP bridge)

- SIM_Rxhandler (0x10e284, libdevdrv icc_sim_common_mtk) — the SIM RX state machine:
  - State 0: reads the first card byte; 0x3F/0x3B (ATR TS) accepted -> State 1.
    **The card DOES answer** (ATR is seen).
  - State 1: drains the SIM HW FIFO (count @baseAddr[34], data @[32]); if
    recDataLen > 0x27 (39) — an RX FLOOD — it calls:
- SIM_StartFaltalReport (0x10a120):
    keepAtrFatal = TRUE; drv_trace8(GRP4, 0x660014E, ..., line 0x157, ...);
    DRV_ICC_GPTI_StartItem(gpt, 1000 ms, gptimer_func, &sim_fatalReportArray[sim]);
- gptimer_func = SIM_fatalErrorReporter (0x10A19C, size 56) — it IS the GPT timer
  callback (IDA's "gptimer_func" name came from its registration) — fires after 1 s
  -> the module fatal report (owner "SIM", code 521) -> MD reset -> loop ~11.5 s.
- The Sim_Card struct field `sim_nullByteIssueGPT` (DWARF) names the issue: the MTK
  "null byte" problem — the FIFO delivering an endless stream (reading 0x00) —
  an RX tide/clock/byte-boundary problem, NOT a dead card.

## Why EVX01 and not stock

The SIM driver code is at IDENTICAL addresses in r253.elf and evx01.elf (verified
via symtab parse: SIM_fatalErrorReporter 0x10A19D, sim_task_main 0x4DF8D9,
sml_give 0x6A4E79, NVRAM_EF_SML_DEFAULT 0x74E0A0 in BOTH) — same code, so the
difference is config/environment: the SIM interface clock/baud source, the RX tide
setup, or the MD clock tree downstream of the ephy/RF init paths we patched through.
R93-R96's "getIMSI -> CIMI -> GENERIC_FAILURE" (card answers, MD reads garbage)
fits the same root: corrupted byte boundaries after ATR.

## New capability banked: the IDA-MCP bridge works from Hermes

- Drive pattern: pipe `initialize` + `open_database` + `execute_python` in ONE
  ida-mcp.exe stdio session, keeping stdin OPEN (a trailing sleep) — closing stdin
  makes the manager enter shutdown mid-call. Delay ~15 s between open and execute.
- The GUI database (user's IDA, evx01.elf from Temp) attaches as backend "gui";
  the queries run on it. evx01.elf copies at Temp and evx01-trial/ are identical
  (md5 a9912e68...); r253.elf (bb2140a4) is a different file with the same symbol
  layout for the SIM chain.

## Next moves

1. Root hunt: the SIM RX tide/clock config — SIM_SetRXTIDE(0xC) path, the sim HW
   config source (NVRAM? custom?), and the clock tree feeding the SIM controller
   on EVX01 vs stock.
2. Tolerance option (one change class): nop the SIM_StartFaltalReport call
   @0x10e380 in SIM_Rxhandler — the modem stops resetting (the SIM stays broken,
   but stage 4 stability becomes observable).
3. Runtime evidence: the trace ID 0x660014E / line 0x157 fires BEFORE the fatal —
   an mdlogger/CCCI trace capture would show the FIFO state at the flood.

## Ladder state

| Stage | State |
|---|---|
| 1 Signature gate | SOLVED, permanent |
| 2 Envelope + CCCI/CLDMA/DSP + MIPI Band-1 | SOLVED |
| 3 Assert family (:85 :387 :529 + 15 thunks) | SOLVED (r7) |
| 3b NVRAM asserts (:1314, SML :3384) | SOLVED (r8, r9) — zero kal_asserts |
| 3c Crash loop | **DECODED: SIM RX-flood fatal (null byte issue)** — fix pending |
| 4 Stable modem -> RILD -> SIM READY | OPEN |
| 5 Registration/bars/data | OPEN |

## Artifacts

- modem_1_lwg_n-EVX01-sweep-r10-smldefault.img  md5 adaa4968ec0e212dac564efc58ebba6f
- evx01.elf (analysis) at Temp + evx01-trial/ (identical, md5 a9912e68...)
- IDA queries: mcp-q1..q6 JSONL + outputs in Temp; decompiles of SIM_Rxhandler,
  SIM_StartFaltalReport, SIM_fatalErrorReporter in session log.
- Logs: r10-boot1.txt dmesg capture (15 MD exceptions, type(6) SIM fatals).
