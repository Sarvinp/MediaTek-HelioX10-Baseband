# Round 122 — Guard Didn't Help: the HANDLER Aborts on the Response; Zero-Args Is the Real Bug (modem-ver-122)

## What happened
- r121 (guarded dumper, index 15) flashed. Data abort @0x4000109
  AGAIN at T+12.4min despite our guard. Rolled back to r97.

## The proof chain (now complete)
- Our guard prevents OUR deref. The abort persists → it's in the
  smu handler's OWN body. r105 (no dumper at all) showed the same.
- So: ANY response to our l4c_smu_read_sim_req request crashes the
  handler — regardless of index (14/15), instrumentation, guards.
- WHY: our calls pass ZEROED args: l4c_smu_read_sim_req(0, idx,
  0, 0, 0, 0) — para=0, len=0, path=0. The in-tree caller
  (sim_file_info_cnf_hdlr @0x38d252) passes r1=file_idx from a
  REAL file-info confirmation and, critically, the request message
  built by l4c_smu_read_sim_req includes OUR zeroed path (11..16)
  and size fields — the SIM task then builds a response whose
  context references/fields are sized/pointed by those zeroed
  values. The handler later dereferences a field that is NULL/
  garbage (0x4000109 = fault addr) because OUR request never
  supplied the context the normal flow establishes.
- In-tree requests work because they originate AFTER a successful
  file-info exchange (selected file, session context).

## ver-123 (the right request, finally)
- Supply REAL arguments to l4c_smu_read_sim_req:
  - src_id: 0 (MOD_L4C) — as before
  - file_idx: 15 (6F07)
  - para: a real 16-byte RAM buffer (static in our thunk)
  - length: 16
  - path: pointer to u16 array {0x7F20, 0x6F07, 0, 0} (GSM dir) —
    or ADF path if needed
  - access_id: 0
- This fills msg fields the zero-args version left NULL, letting
  the SIM task build a well-formed response the handler digests.

## State
- Phone: r97 (rollback), booting.
