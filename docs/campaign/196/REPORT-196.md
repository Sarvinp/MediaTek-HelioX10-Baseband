# Round 196: l4c_at_ready_rind Callers — DECODED
**Folder:** modem-ver-196
**Date:** 2026-10-26
**Method:** IDA decompilation of all three callers found by corrected B.W scan

---

## The THREE callers of l4c_at_ready_rind (sends +EIND:128)

### Caller 1: l4c_power_on_stage1_finished_ind @ 0x39A9E0 (boot path)

```c
void l4c_power_on_stage1_finished_ind() {
    l4cuem_get_battery_status_req(&v7, v8);   // battery status
    l4cuem_rtc_get_hw_time_req(0, 0, v5);     // RTC time
    l4c_eq_power_on_lind(v1[11], v7, 2, v6);  // power-on indication

    if (l4c_comm_ptr_g[11] == 1) {
        // Mode 1: trace only, NO at_ready
        dhl_trace(2, 0, 114294927, 0, v3, v4);
    } else {
        // Mode != 1: SEND +EIND: 128
        *rmmi_ptr_g = 42;  // port switch
        l4c_at_ready_rind();
        *rmmi_ptr_g = saved;
    }
}
```

**Gate:** `l4c_comm_ptr_g[11] != 1`
**Meaning:** During power-on stage 1, if the L4C common context flag
at offset 11 is not mode "1" (whatever mode 1 means — likely "mux-only
boot"), at_ready fires.

**Status on custom build:** Unknown — depends on the power-on state
machine reaching stage 1 completion. If the dead SIM chain prevents
stage 1 from completing, this path is blocked.

---

### Caller 2: rmmi_uart_cmux_dlc_connect_ind_hdlr @ 0x3A6600 (muxd path)

```c
void rmmi_uart_cmux_dlc_connect_ind_hdlr(int a1) {
    // First connect for modem 105: reset counter to 1
    if (rmmi_cid_2_port(0) <= 0xE && rmmi_current_mod_id == 105) {
        current_cmux_cid_54845[0] = 1;
    }

    // Open UART, set owner, update bitmask...
    RMMI_UART_Open(port, 105);
    rmmi_root_plugin_uart(port);
    rmmi_root_set_uart_owner(cid, modem_index);

    // *** THE CRITICAL GATE ***
    if (current_cmux_cid_54845[modem_index] == 5) {
        *rmmi_common_ptr_g = 1;
        *rmmi_ptr_g = 42;
        l4c_at_ready_rind();   // SEND +EIND: 128
        *rmmi_ptr_g = saved;
    }

    ++current_cmux_cid_54845[modem_index];  // always increment
}
```

**Gate:** `current_cmux_cid_54845[modem_index] == 5`
**Meaning:** The FIFTH CMUX DLC channel connection triggers at_ready.

**Counter sequence (modem 105, index 0):**
| DLC connect | counter before check | check ==5? | increment after |
|-------------|---------------------|------------|-----------------|
| 1st | 1 (reset by line 17) | No | 2 |
| 2nd | 2 | No | 3 |
| 3rd | 3 | No | 4 |
| 4th | 4 | No | 5 |
| **5th** | **5** | **YES → at_ready!** | 6 |

**Status on custom build:** The muxd connects DLC channels during CMUX
negotiation. If the modem accepts fewer than 5 DLC connections before
the muxd's ~10s timeout, at_ready never fires.

**KEY QUESTION:** How many DLC channels does the modem actually accept?
The muxd is configured for 12 virtual ports. If the modem only accepts
4, the counter stops at 5 (incremented to 5 by 4th connect, but 5th
connect never happens to check it).

---

### Caller 3: rmmi_uart_cmux_close_down_ind_hdlr (muxd close path)

Not yet decompiled — fires when a DLC channel closes. Likely calls
at_ready conditionally (perhaps to re-announce readiness after a
channel reconnect).

---

## Analysis: Why +EIND:128 doesn't fire on r190

Two possible reasons (not mutually exclusive):

### Reason A: Boot path blocked
`l4c_power_on_stage1_finished_ind` never runs because the power-on
state machine doesn't reach stage 1 completion (dead SIM chain prevents
the boot sequence from advancing).

### Reason B: Muxd path blocked (fewer than 5 DLC connections)
The muxd connects DLC channels, but the modem accepts only 4 or fewer
before the muxd's timeout. The counter reaches 5 (after 4th connect
increments it) but no 5th connect arrives to trigger the check.

### Most likely: BOTH are blocked
- The boot path is blocked by the dead SIM chain
- The muxd path is blocked because the modem's CMUX implementation
  doesn't accept enough DLC connections (possibly because accepting
  the 5th channel requires a subsystem that's dead)

---

## Practical fix options

### Option 1: Patch the DLC counter check from ==5 to >=1
- Change the comparison at 0x3A66CC from `==5` to `>=1`
- This makes at_ready fire on the FIRST DLC connection
- Any muxd connect would trigger +EIND:128
- **Simplest path to unblocking the RILD chain**

### Option 2: Force-call at_ready from the boot path
- Remove the condition in l4c_power_on_stage1_finished_ind
- Always call at_ready regardless of l4c_comm_ptr_g[11]
- Risk: might fire before muxd is ready to receive it

### Option 3: Directly call at_ready from our existing trampoline
- Add a BL to l4c_at_ready_rind in the sim_ready trampoline
- Fires alongside the sim_ready handler
- But need to verify bit 7 of EIND bitmap is set

---

## Next evidence needed

To distinguish Reason A vs B:
1. Count actual DLC connections in the muxd radio log (how many
   CMUX channel opens before timeout?)
2. Or: decompile the 3rd caller for additional conditions

But for the practical goal (get bars), Option 1 (patch ==5 to >=1)
is the cheapest single-byte change that could unblock the chain.
