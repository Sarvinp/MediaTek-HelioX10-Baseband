# EVX01 R11+ — root-hunt round: code path CLEARED, environment narrowed (2026-12-12, Hermes)

Follow-up to EVX01-R11-521-ROOT-20261212.md. The SIM clock root hunt, round 1:
three hypotheses tested, two eliminated, the suspects narrowed.

## What was tested this round

### 1. The SIM driver code hypothesis — ELIMINATED

Full ROM byte-diff of stock r253.elf vs evx01.elf (both 7,669,520-byte ROM
sections): **76,611 differing bytes** — the two are different builds (recompiled
CUs, shifted link layout), NOT "same binary + patches". But the SIM-relevant
functions are functionally IDENTICAL — every diff in them is a 2–10-byte BL/BLX
re-encoding to moved shared targets:

- SIM_Initialize (0x10d4c4): zero diffs
- SIM_Rxhandler (0x10e284): 10 B @+0x178 (call offsets only)
- SIM_StartFaltalReport: 6 B @+0x68; sim_nullByteIssueGptTimeout_0/1: 2 B each
- sim_task_main: 2 B; SIM_CMD/SIM_WaitEvent: 2–10 B each

The SIM register constants are identical (conf 1489, tide 1, base+32=62,
SIM_SetRXTIDE flows). **The crash root is NOT the SIM driver code.**

### 2. The driver-config source — decoded, no anomaly

SIM_Initialize decompile: format/power from sim_cb[1]/[2] (the Sim_Card state),
voltage class B 3.0V vs C 1.8V via DRV_ICC_PMU_setVolt, the controller base
0x800C0000 (interface check), direct GPIO writes at 0x880B0160/0x880B0140, and
the driver's true source path: driver/devdrv/usim/src/icc_switchControl_mtk_0.c.
The power class flows from the card-detection state machine — same code on stock.

### 3. The AP-side trace/PMU/sleep avenues — checked, dry

- dmesg PMIC lines: only AUXADC RPC noise; no vsim regulator events.
- mdlogger: /system/bin/emdlogger1 starts and runs, but the output is the binary
  CATCHER mux format; decoding requires the pstrace DB + a parser (parked as a
  tooling project; the trace DB exists at build/.../pstrace_db/).
- ephy_rf_custom_error_check.c = compile-time #error checks only; the runtime
  assert banner came from the closed libephy checker.
- CCCI sleep/wakeup: no printed handshake differences between stock and EVX01.

## Where this leaves the root cause

The driver code is identical, the NVRAM works with stock code (proven Dec 8),
the DB is the same BPLGU line. What remains:

1. **The MD clock-tree state at SIM init** — downstream of the ephy/MIPI/RF
   config paths whose asserts the sweep killed. Those asserts were reporting
   REAL config failures; nopping them let execution continue with the configs
   in whatever state the failing path left them. If the SIM controller's source
   clock is wrong, the card answers (ATR) and every byte after corrupts —
   exactly the observed null-byte flood.
2. **The EVFIX-modified MDDB MIPI tables** — the only data delta vs stock
   (terminators added by the earlier fix). A subtle table-content difference
   beyond the terminators would deform the ephy/MIPI init the same way.

## Next experiments (in order of decisiveness)

1. **A/B the original stock BPLGU DB against r11** — the wrevent asserts are
   already dead in r11, so the unmodified DB's table walks continue past the
   old fatal points. If the crash signature changes, the DB/MIPI tables are
   implicated. One TWRP file swap, fully reversible.
2. The ephy config register audit: capture the MIPI/ephy register state at the
   crash window (the CCCI1-DUMP regions already contain some MD memory; a
   targeted decode of the clock/ephy registers from the exception dump).
3. The mdlogger trace decode (the pstrace DB parser) — the driver's own prints
   ("[SIM:%d] null timeout %d", the init traces) would settle the clock
   question directly.

## Artifacts

- elfdiff.py + the full diff log (2.6 MB) at
  C:\Users\Sarv\AppData\Local\hermes\cache\terminal-output\out-1797034387-12244-da70.log
- IDA queries q11–q12 (SIM_Initialize, SIM_L1Reset, SIM_PTSProcess decompiles).
- Live image remains r11 (md5 dd2a931b).
