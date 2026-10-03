# Round 96 — Sweep VERDICT: SMU Read Path Is Dead; One Plan Remains (modem-ver-96)

## Final sweep result
- 25 min runtime = full 40-index coverage. Query fired at the right
  phase → STILL GENERIC_FAILURE. State flip-flopped READY/NOT_READY
  (the transition side-effect), settled READY, 1 known-class assert.

## The three-strikes verdict on SMU (evidence from R62..R96)
1. R62/R74: request reaches SIM task but completion never fills cache
2. R90/R95: cnf entry-hook capture NEVER saw IMSI-shaped data
3. R95: exhaustive file_idx sweep 0..39 → zero captures
=> l4c_smu_read_sim_req is a dead API on this USIM build (as R62
   suspected: legacy-2G-only path).

## Remaining viable plan (R89-B, never executed): PHB ctrl-block
- phb_IO_sim_read_record (@0x40efd4) builds the universal 0x4BF read
  with file_id from a CONTROL BLOCK's descriptor — phonebook uses it
  DAILY successfully on this exact card.
- Craft a minimal ctrl-block (or reuse an allocated one via
  phb_IO_create_cntx then overwrite desc file_id=0x6F07, path=3F00
  7F20 6F07... for USIM: 3F00 A0000000871004 6F07) and call it.
- Capture via existing hooks (lrsp redirect / cnf capture).

## State
- Phone: r95 + v4, READY (stability unchanged by sweep — design
  validated as safe even if unproductive).
