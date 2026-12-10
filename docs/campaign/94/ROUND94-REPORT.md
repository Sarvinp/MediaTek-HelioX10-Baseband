# Round 94 — Mystery Broken Edit Repaired; Real Caller of Read_req Found (modem-ver-94)

## What wedged the server (solved)
- An UNCOMMITTED edit (not from this session) added a broken
  htc_r93_entry_stub (corrupted asm strings) to custom_imsi_thunk.c
  + a keep5 anchor in customer_at_command.c -> compile/link death at
  18:08. Preserved at /tmp/custom_imsi_thunk_r93_broken_edit.c.bak;
  both files restored to r90 state (git checkout); build green again
  (ELF 18:52).

## Real-caller analysis (fresh ELF)
- l4c_smu_read_sim_req @0x392838 has exactly TWO BL callers:
  0x6a732c = our try_fill (r90) and 0x38d252 inside
  sim_file_info_cnf_hdlr — which passes r1 = file_idx FROM msg+8 of
  a file-info confirmation (i.e., the enum value flows from the SIM
  task at runtime; constants never appear as immediates).
- File-id/attr pair table found @~0x14cf75 ((6F07,9B00),(6F06,2E00),
  (6F05,8200)...) but that maps id->attr, not index->id. Enum table
  not located by pattern.

## Consequence
- We CANNOT read the IMSI file_idx from a call site (it's dynamic).
  Correct approach for ver-95: make our capture LOG msg+8 (the
  file_idx) of every cnf that passes, and instead of guessing the
  index, issue l4c_smu_file_info_req-style discovery OR mimic
  sim_file_info_cnf_hdlr's flow.

## State
- Server tree: REPAIRED, building clean. Phone: r90 + v4, stable.
