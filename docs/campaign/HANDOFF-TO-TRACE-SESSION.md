# HANDOFF — from the 2026-12-12 session (r10–r12 night) to the trace-decode session

You (the trace-decode session) already read the R11/R12/taskmap reports. This note
adds what ONLY the previous session's working memory holds. Everything else is in
docs/campaign/.

## The unique artifacts from the r10–r12 night

| File (in evx01-trial/) | What it is |
|---|---|
| EVX01-R10-CRASH-DECODE-20261212.md | the SIM fatal chain decode |
| EVX01-R11-521-ROOT-20261212.md | 521 = KAL stack_system_error decode |
| EVX01-DB-AB-20261212.md | MDDB A/B elimination |
| EVX01-ADDEDTASK-CORRECTION-20261212.md | task-enum + final elimination + ttyMT0 + trace-filter findings |
| EVX01-R12-VERDICT-20261212.md | the remap is load-bearing (boot-hang proof) |
| EVX01-TASKMAP-OFFBYONE-20261212.md | off-by-one hypothesis + V24P59 revision-mismatch note |
| modem_1_lwg_n-EVX01-CUMULATIVE-REFERENCE.img | r11 = the live reference (82 B / 22 sites) |
| ladder-20261212.html | the ladder (stage 3c position) |

IDAPython query outputs (host Temp): mcp-q7..q14-out.txt — the decompiles of
gptimer_func/SIM_fatalErrorReporter, both sim_nullByteIssueGptTimeout watchdogs,
SIM_Initialize, SIM_L1Reset, SIM_PTSProcess, mipi_combine_data, and the
mipi_sch_trx_subband_evt_data_configure_process walker.

## The findings you must not re-derive (verified, do not redo)

1. The crash chain: SIM_Rxhandler(0x10e284) RX-flood >39 B after a VALID ATR ->
   SIM_StartFaltalReport(0x10a120) -> 1 s GPT timer -> gptimer_func =
   SIM_fatalErrorReporter(0x10A19C) -> KAL stack_system_error(521) -> type(6)
   reset loop. The card ANSWERS (ATR seen); bytes after ATR corrupt.
2. ELIMINATED (do not re-test): SML/SMU NVRAM data (r10), the reporter chain
   (r11), SIM driver code/constants (ROM diff = functionally identical to stock
   r253), MDDB tables (A/B: pristine stock DB = identical crash), LDI tables
   (400/400 identical), trace filters UL1C_PRI1-4 (identical), the bypass
   feature flag (= 1, enabled, correct), the task remap (r12: load-bearing —
   nopping it = system boot hang, reverted; do NOT retry).
3. The walker/records: MIPI tables = 12-byte records {start, end, TYPE, ...},
   TYPE 0 = terminator, 3 = the valid subband type; the walker breaks at 0 and
   skips non-3. The invalid formats reaching mipi_combine_data default = the
   EPHY assert values. The data source = NVRAM via
   UL1D_MIPI_StoreNvramDataTo{Rx,Tx}{Evt,Data}Table (functionally identical to
   stock) — the tables come from the NVRAM UL-MB/UL-MP records, NOT the DB.
4. EVX01 vs stock deltas that are REAL: the task enum +1 (mod_task_g), .data
   +10,456 B, 76 KB ROM rebuild delta. All self-consistent artifacts of the
   rebuild — no static mismatch found anywhere after exhaustive comparison.
5. The V24 vs V24P59 revision-mismatch hypothesis: the phone shipped V24P59
   (BPLGU: 1506V24P59_2508_1112); the build tree = base V24. Unresolved — the
   bisection build (pristine V24, zero custom additions) or P59 sources would
   settle it.
6. The debug channel: MD console = ttyMT0, 921600n1 (AP-visible device), silent
   while traces are gated. emdlogger1 runs but captures nothing (no new
   MDLog dir). debug.mdlogger.Running property = consumed/ignored. The
   enable_mdlog.py (modem-ver-177) + mdlog_check.py (modem-ver-162) scripts
   from the earlier campaign = the promising enablement path you already found.
7. The stock muxraw reference: /d/HTC-Modem/phase-375-readonly-2026-12-07/
   stock-mdlogger-reference/MDLog1_2026_1209_144730.muxraw (4.9 MB, binary
   CATCHER format — not plain ASCII; needs the pstrace decode).

## The state

- Live: r11 (dd2a931b) + the kit-pinned pristine stock DB (5353d505).
- Banked negatives: r10, r11 (reporter nop), r12 (remap nop — DO NOT REFLASH).
- The elimination ledger: every static artifact compared and matching; the
  remaining root = runtime/dynamic (clock/baud timing or the card protocol).

## The recommended order (unchanged)

1. Enable the MD trace port (enable_mdlog.py path) -> capture one crash window
   (the loop is ~11.5 s; ~2 min of capture = 5 windows).
2. Decode the muxraw against the pstrace DB
   (build/LCSH6795_LWT_L/LWG/dhl/database/pstrace_db/codegen_single_Modem.ptr)
   — read the null timeout counters, the exact RX bytes, the PMU voltage.
3. Then: fix the clock/config, port the newer-MOLY null-byte workaround, or
   (if the traces show card-specific protocol quirk) the card-swap bisect
   becomes relevant again.
