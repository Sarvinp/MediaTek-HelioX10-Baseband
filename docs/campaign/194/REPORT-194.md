# Round 194: l4c_at_ready_rind Caller Trace
**Folder:** modem-ver-193 → modem-ver-194
**Binary:** r180_base.elf
**Date:** 2026-10-26

---

## Key discovery from l4c_main decompilation

`l4c_main` (0x38C9D9, 2432B) is the L4C message dispatcher. It does NOT
directly call `l4c_at_ready_rind`. Instead, it uses indirect function
tables:

### Function tables in l4c_main:
| Table | Message range | Mechanism |
|-------|--------------|-----------|
| `l4c_ind_ft` | 0x68E–0x713 (indication msgs) | Function pointer array indexed by (msg_id - 0x68E) |
| `l4c_cnf_ft` | 0x5E6–0x68D (confirmation msgs) | Function pointer array indexed by (msg_id - 0x5E6) |
| `l4c_req_ft` | 0x714–0x724 (request msgs) | Function pointer array indexed by (msg_id - 0x714) |
| `customer_l4c_msghdlr` | catch-all | Custom handler (2 bytes = empty stub in our build) |

### The RMMI pump — closest mechanism to AT_READY

After processing any confirmation-class message (0x5E6-0x68D) or NVRAM
read confirm (0x1AAD), `l4c_main` runs the "RMMI pump":

```c
// After cnf dispatch:
rmmi_srcid_2_cid(rmmi_ptr_g->src_id);
if (cid <= 0x18 && (1 << cid) & rmmi_common_ptr_g->pending_mask)
    rmmi_process_multi_cmd(cid);

// Poll all UART channels for pending AT commands:
for (j = 0; j < 25; j++)
    if (rmmi_root_is_uart_owner(j) && rmmi_common_ptr_g->ch[j].pending_cmd != 0)
        rmmi_process_one_cmd(j);
```

This is the "config read finished → run deferred AT init" mechanism.
`l4c_at_ready_rind` is most plausibly invoked:
1. Inside `rmmi_process_multi_cmd` or `rmmi_process_one_cmd`
2. As an entry in `l4c_ind_ft` or `l4c_cnf_ft` table
3. From `nvram_read_cnf_hdlr` (msg 0x1AAD) which triggers the RMMI pump

---

## The full chain (hypothesis)

```
1. SIM task (dead in custom build) would normally:
   → Detect SIM card
   → Send SIM_READY_IND message to L4C

2. l4c_main receives msg, dispatches to rac_l4c_sim_ready_ind_msg_handler
   → Sets RAC state flags (rac_ptr_global+378=1, +379=2)

3. RAC processes the state change
   → Sends confirmation to L4C

4. l4c_main processes the confirmation
   → Runs RMMI pump (rmmi_process_multi_cmd / rmmi_process_one_cmd)

5. RMMI pump finds pending "AT init" command
   → Eventually calls l4c_at_ready_rind
   → +EIND: 128 is sent

IN OUR BUILD: Step 1 never happens (SIM task dead)
→ Steps 2-5 never execute
→ +EIND: 128 is never sent
```

---

## Status: Hypothesis (not confirmed)

The exact call path from l4c_main → l4c_at_ready_rind remains unproven.
The indirect function tables (l4c_ind_ft, l4c_cnf_ft, l4c_req_ft) are
not resolved by the current IDA analysis adapter. To confirm:

1. Decompile `rmmi_process_multi_cmd` and `rmmi_process_one_cmd`
2. Dump the `l4c_cnf_ft` and `l4c_ind_ft` table entries
3. Or: search for l4c_at_ready_rind's address in the table data region

---

## Files in this round

- `find_eind_caller.py` — search script
- `REPORT-194.md` — this report
