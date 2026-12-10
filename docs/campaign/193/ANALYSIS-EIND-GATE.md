# Static Analysis: EIND AT_READY Bit Gate — COMPLETE
**Folder:** modem-ver-193
**Binary:** r180_base.elf (SHA-256 f21a29a4...)
**Date:** 2026-10-26

---

## Discovery: The exact functions that send +EIND URCs

### l4c_at_ready_rind @ 0x3A1EC9 (sends +EIND: 128)
```c
void l4c_at_ready_rind() {
    // Mark AT_READY as "indication sent" (internal tracking)
    *(DWORD*)(rmmi_ptr_g + 668) |= 0x80;

    // Check user's EIND bitmap — only send if enabled
    if (*(DWORD*)(rmmi_ptr_g + 120) & 0x80) {
        rmmi_write_to_uart("+EIND: 128", 10, 1);
    }
}
```

### l4c_tcm_ready_rind @ 0x3A28F9 (sends +EIND: 64)
```c
void l4c_tcm_ready_rind() {
    rmmi_ptr_g[0] = 42;  // temporary port switch
    *(DWORD*)(rmmi_ptr_g + 668) |= 0x40;
    if (*(DWORD*)(rmmi_ptr_g + 120) & 0x40) {
        rmmi_write_to_uart("+EIND: 64", 9, 1);
    }
    rmmi_ptr_g[0] = saved;  // restore
}
```

---

## Key findings

### F1: Two conditions gate +EIND:128 — Confirmed (static)
1. `l4c_at_ready_rind()` must be CALLED
2. Bit 7 (0x80) must be set in the user's EIND bitmap at `rmmi_ptr_g + 120`

Since +EIND:64 IS sent, the bitmap mechanism works (bit 6 is set).
The question is whether `l4c_at_ready_rind` is ever called.

### F2: No direct callers of l4c_at_ready_rind — Confirmed (static)
IDA's cross-reference analysis shows zero direct BL instructions to
0x3A1EC9. The function is called indirectly through:
- A message dispatch table (L4C handler array)
- A callback function pointer
- An ILM message handler registration

### F3: rmmi_ptr_g at 0xF32747E0 — Confirmed (symbol table)
The global variable holding the RMMI context pointer.
- Offset +120: user's EIND enable bitmap (set by AT+EIND=<n>)
- Offset +668: internal "indication already sent" tracking bitmap

### F4: The EIND bitmap at +120 — Confirmed (static + runtime inference)
Since +EIND:64 is sent, bit 6 (0x40) is set in the bitmap. This means
either:
- The default bitmap value includes bit 6 (checked during rmmi_init_context)
- The muxd/rild sends AT+EIND with bit 6 during handshake
- Both EIND:64 and EIND:128 use different default paths

### F5: What calls l4c_at_ready_rind — Unknown (requires trace)
The caller is not statically identifiable from the binary. It is likely:
- An L4C (Layer 4 Control) message handler that fires when the AT
  subsystem reports "ready"
- Part of the modem's boot state machine that advances through
  initialization phases
- Related to the SIM/M SMS/PHB subsystem completion (which is dead
  in the custom build)

---

## EIND sender function map

| Function | Address | Size | Sends | Bit | Bitmap offset |
|----------|---------|------|-------|-----|---------------|
| l4c_tcm_ready_rind | 0x3A28F9 | 72B | +EIND: 64 | 6 (0x40) | +120, +668 |
| l4c_at_ready_rind | 0x3A1EC9 | 64B | +EIND: 128 | 7 (0x80) | +120, +668 |
| l4c_phb_startup_finish_rind | 0x3A1FB1 | 136B | +EIND: (bare) | — | +120, +668 |
| l4c_cc_speech_rind | 0x3A1F41 | 60B | (speech) | — | — |
| l4c_cphs_display_cfu_rind | 0x3A1F09 | 56B | (CFU) | — | — |

All in the same code region (0x3A1Exx-0x3A29xx), all L4C *rind functions.

---

## Interpretation (clearly labeled)

### Confirmed
- The code path for sending +EIND:128 exists in the binary
- It requires l4c_at_ready_rind to be invoked
- It also requires bit 7 in the EIND bitmap
- +EIND:64's sender works, proving the mechanism is functional

### Hypothesis
- l4c_at_ready_rind is called by a boot-state-machine message when
  the AT subsystem completes initialization
- The AT subsystem's initialization depends on SIM/M subsystem readiness
- The SIM subsystem is dead code in the custom build
- Therefore l4c_at_ready_rind is never called → +EIND:128 is never sent

### Unknown
- The exact caller of l4c_at_ready_rind (indirect call through dispatch)
- Whether the EIND bitmap at +120 has bit 7 set at runtime
- Whether the boot state machine reaches the AT_READY state at all
- Whether the trampoline/NWSEL situation is related to this

---

## Next step

To determine who calls l4c_at_ready_rind:
1. Search for the function's address (0x3A1EC9) in function pointer tables
2. Look for L4C message handler registration tables
3. Check if l4c_at_ready_rind is registered as a callback for a specific
   message ID

This is a pure static-analysis task — no phone interaction needed.
