# Round 195: Dispatch Table Resolution & MOVW/MOBT Scan
**Folder:** modem-ver-195
**Date:** 2026-10-26

---

## Executive summary

After exhaustive static analysis, **no mechanism was found that statically
references `l4c_at_ready_rind`** — no BL instruction, no function table entry,
no literal pool reference, no MOVW/MOBT pair. Yet `l4c_tcm_ready_rind` (same
situation) fires successfully at runtime. The call mechanism is runtime-built.

---

## Tables resolved (all 315 entries)

### l4c_ind_ft (indication msgs 0x68E–0x711, 132 entries)
- VA: 0x725938, all 132 entries populated
- Contains: l4ccsm_cc_* handlers (call control)
- **l4c_at_ready_rind: NOT present**
- **l4c_tcm_ready_rind: NOT present**

### l4c_cnf_ft (confirmation msgs 0x5E6–0x68B, 166 entries)
- VA: 0x72565C, all 166 entries populated
- Contains: l4ccsm_cc_* confirmation handlers
- **l4c_at_ready_rind: NOT present**
- **l4c_tcm_ready_rind: NOT present**

### l4c_req_ft (request msgs 0x714–0x724, 17 entries)
- VA: 0x7258F4, all 17 entries populated
- Contains: mostly l4c_null_hdlr + 3 LBS handlers
- **l4c_at_ready_rind: NOT present**
- **l4c_tcm_ready_rind: NOT present**

---

## MOVW/MOBT scan result

Searched entire code region (0–0x750000) for Thumb-2 MOVW+MOBT pairs
that load 0x3A1EC8 (at_ready) or 0x3A28F8 (tcm_ready):

- **MOVW/MOBT for at_ready: 0 matches**
- **MOVW/MOBT for tcm_ready: 0 matches**

---

## rmmi_process_one_cmd analysis

Decompile shows it's a character-level AT command parser that:
1. Reads from the RMMI ring buffer
2. Extracts individual AT commands
3. Dispatches to `rmmi_cmd_processor`
4. Does NOT call any l4c_*_rind function

---

## Conclusion: The rind call mechanism is runtime-built

Since:
1. Zero static references to either rind function exist
2. tcm_ready DOES fire at runtime (EIND:64 confirmed 3x)
3. The l4c dispatch tables contain completely different handlers

The mechanism must be:
- **Linker-generated veneers** (long-distance call trampolines)
- **A runtime-initialized callback** (function pointer computed and stored at boot)
- **An inline B.W branch chain** through intermediate thunks

This means we CANNOT find the caller through static analysis alone.
A runtime instrumented trace would be needed.

---

## Practical recommendation

Given that static analysis has exhausted its reach:

**Option A (most practical):** Force-call `l4c_at_ready_rind` from the same
code path where `l4c_tcm_ready_rind` fires. Since tcm_ready works, we know
the call context is valid. We can:
- Find the BL instruction that calls tcm_ready (via its veneer)
- Place a second BL to at_ready at the same location
- This bypasses the entire dead SIM chain

**Option B (pure brute force):** Directly write the EIND bitmap bit 7 and
call the URC write function from our existing trampoline.

**Option C (runtime trace):** One instrumented boot with a caller trap
at l4c_tcm_ready_rind entry to capture the actual call chain via LR.

---

## Files in this round

- `scan_dispatch.py` — function table + MOVW/MOBT scanner
- `dump_tables.py` — l4c dispatch table dumper with symbol resolution
- `REPORT-195.md` — this report
