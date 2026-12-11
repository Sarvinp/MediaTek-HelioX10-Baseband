# Round 89 — Raw Read Message Format DECODED (msg 0x4BF); Receiver Hunt Next (modem-ver-89)

## Decoded this round (disasm-verified)
```
phb_issue_IO_read(ctrl) → phb_IO_create_cntx →
  ctrl[0x22]==1 ? phb_nvram_read : phb_IO_sim_read (@0x40f9f4)
phb_IO_sim_read → phb_IO_sim_read_record (@0x40efd4):
  - phb_data_desc_file_id_to_desc (EF→descriptor)
  - builds msg via construct_int_local_para:
      msg[4..5] = file_id (u16)
      msg[6..7] = record/index
      [8] = size
  - path = phb_desc_get_file_path + sim_get_full_path
  - sends msg 0x4BF (PHB_SIM_READ_REQ) → SIM task
```
=> The RAW CARD-READ MESSAGE format is fully known: file_id, record,
size, path. Reading 6F07 = crafting this message with file_id=0x6F07.

## Two ver-90 implementation options
A. Find the SIM task's 0x4BF receiver (sim_main @0x4e63cd window shows
   no direct cmp — dispatch may be table-based or in sim_task_main's
   queue handler) and send the crafted msg directly.
B. (SIMPLER) Call phb_IO_sim_read_record with a crafted control block
   whose descriptor targets 6F07 — the function does everything else.
   Requires the ctrl-block layout (phb_IO_create_cntx output shape).

## Response path (capture)
phb_read_confirm → ... → l4c_phb_read_usim_lrsp (empty stub) — our
redirect-capture point stands ready (r75 trick).

## State
- Phone: r81 + v4, stable (no flash — RE round)
- Committed
