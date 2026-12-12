# EVX01 assert semantics + the added-task discovery (2026-12-12, Hermes — clock-hunt round 2)

## The killed asserts were data validators — decoded

- `wrevent_mipi.c:529` (in ul1d_mipi_changeDataFormat): a switch on the MIPI
  DATA FORMAT TYPE — the assert fires when the format value is outside 1–4.
- `mml1_rf_mipi.c:387` (MML1_MIPI_Gen_Data): same — the format outside 1–5
  (also :369/:384 for width != 8).
- `ephy_rf_error_check.c:85` (EPHY_ErrorCheck_Data_Seq_Type): the function IS
  the assert — callers pass the invalid value as the para. The original
  (0,1,0) paras = seq_type 0: the table walk read a ZERO format/seq entry.

So the r2–r6-era asserts were reporting garbage entries in the MIPI/EPHY
table data; the sweep killed the validators and the garbage flowed on.

## The walker/data path — exonerated layer by layer

- ul1d_mipi_changeDataFormat / CopyProcDataToTable / UL1D_MIPI_SetImmBSI:
  byte-identical between stock r253 and evx01.
- The UL1D_MIPI_StoreNvramDataTo{Rx,Tx}{Evt,Data}Table 9-byte "diffs" = only
  literal-pool address shifts (the .data table destinations moved 8 B in the
  relink — self-consistent per build, harmless).
- **The compiled LDI tables: 400 entries each, 100% identical** (name/size/
  total/ver, LID-for-LID).

## The new discovery: EVX01 has ONE MORE TASK than stock

- `mod_task_g` (the task-ID→index map, 0xF2771B94, 0x840 B): 214/2112 init
  bytes differ — every task index from the first entry is +1 in EVX01.
  A task was ADDED near the head of the task list.
- .data (CACHED_EXTSRAM): stock 0x4616C vs EVX01 0x48A44 — +10,456 B.
- **`Application_Initialize` differs by 35 B @+0x29c (+5 B @+0x2d8) — the
  signature of an added task-creation call.**

## Why this matters for the 521 fatal

The KAL stack_system_error reports the CURRENT task (SIM) — but with the
whole task numbering shifted, any index-sensitive path (task/stack table
lookups, queue indices) can land on the wrong entry. The SIM task's own
stack/queue config may effectively be different in EVX01 even though the
creation code is "the same". The added task is also plausibly the reason
the EVX01 build behaves differently at all.

## Next steps

1. Decompile `Application_Initialize` (0x3628c-ish region) in BOTH ELFs and
   diff the call sequence — identify the ADDED TASK (name, stack size,
   queue, priority) and what feature enabled it.
2. From the task name → the enabling #ifdef in the tree → decide whether the
   build config can disable it (a clean rebuild config change) or whether
   the SIM task's stack config needs a matching adjustment.
3. If the added task is benign, the clock-tree hunt continues at the RAM-init
   data level: the .data +10 KB delta beyond mod_task_g (the globals added).

## Live state (unchanged)

r11 image (md5 dd2a931b) + the kit-pinned pristine stock DB (5353d505).
