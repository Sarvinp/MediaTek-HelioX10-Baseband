# Round 106 — r105 Crash Analysis: Handler Itself Aborts; Desc-Table Route Designed (modem-ver-106)

## What happened
- r105 flashed; T+12min data abort @0x3d096d = ORIGINAL handler body
  (+0x18), past our guarded capture. Rolled back to r97 (phone OK).

## Reading (closes the L4C-raw-read route)
- Our crafted raw-6F07 0x4BF response reached smu_sim_read_cnf_
  handler; the HANDLER (not our code) dereferences smu-specific
  fields that are garbage for the raw-file response shape → abort.
- Combined with r98-r104 evidence, the full picture:
  * SMU handler: accepts only enum-based requests, processes those
    fine (r90/95 stable), but the USIM IMSI enum doesn't exist.
  * PHB task: has the raw-file engine (phonebook daily) but custom
    code cannot execute there (per-task protection).
  => The MD architecture itself walls us off from BOTH response
  paths for a raw 6F07 read.

## ver-106 design (data-only, no new code contexts)
- The PHB task reads phonebook EFs through DESCRIPTOR tables
  (phb_data_desc_file_id_to_desc @0x402714 maps known ids; the
  desc supplies file_id+path to phb_IO_sim_read_record).
- Plan: locate the runtime desc table, patch ONE phonebook entry's
  file_id → 0x6F07 + path 3F007F20 (DATA change in RAM-static
  table = the MD image's .data), then trigger a normal PHB read of
  that 'file' via a 0xD1C message. The PHB task does all execution
  itself — no protection violation, and the read result flows
  through phb_IO_sim_read_cnf INSIDE PHB (which we can't hook, but
  we don't need to: we can make the PHB WRITE the result somewhere
  readable? No — simpler: the read cnf updates the phonebook entry
  data, readable via AT+CPBR from rild! CPBR round-trip = our
  readout channel, entirely through legitimate interfaces.)
- Next steps: find desc table symbol (phb_get_data_desc_bytes
  @0x402cf9 exposes it), patch entry, send 0xD1C, read via CPBR.

## State
- Phone: r97 + v4, READY, stable (rollback verified).
