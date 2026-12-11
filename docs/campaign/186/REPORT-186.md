# Round 183-188: SIM-Ready Trigger Campaign (modem-ver-182 through -188)

## Objective
Force the NWSEL (network selection) task to start PLMN search on the
custom MOLY build by artificially triggering the SIM-ready handler,
bypassing the dead SIM-task substrate.

## Base
All builds derive from **r180f.img** (clean source build + 8 ROM table
guards, md5 `4a0536cd59f713460aafdd5d538b8b32`).

## Build lineage and results

| Build | Change | Crash (time, location) | Interpretation |
|-------|--------|----------------------|----------------|
| r183  | P1: validator bypass @0x491690; P2: LDR R0,[R4,#8] @0x488d7c; P3: BL sim_ready @0x488d7e | fatal EL1 @212s, addr 0x1EA2E9→**EPHY_TX_PRACH_Config +200** | **Modem scanned, synchronized to a cell, attempted random access.** First time in project history the custom build reached the PRACH stage. |
| r184  | P4: EPHY_TX_PRACH_Config nop @0x1EA220 | fatal EL1 @202s, addr 0x1E9E89→**EPHY_RF_READ_NVRAM_DATA_ALL +172** | PRACH nop worked; next crash is the NVRAM read-back exercising garbage records when L1 selects a band. |
| r185  | P5: per-band read stub (bx lr @0x1E9CE4) | same crash @233s | Per-band stub insufficient; caller dereferences uninitialized data. |
| r186  | P6: FULL EPHY_RF_READ_NVRAM_DATA_ALL stub @0x1E9DDC | fatal **NWSEL** @298s, addr 0x494329→**sim_ready handler +121 (memcpy LR)** | Read-back stub worked; sim_ready handler now fires but crashes writing to `nwsel_global_ptrs` state (+0x6D8 offset). Global state not initialized. |
| r187  | Trampoline in PRACH dead-space (0x1EA224): clean 256B fake SIM data + valid IMSI 43211..., BL sim_ready, tail-call reg_init | fatal NWSEL @298s, addr 0x4942A7→**reg_init +778** | **sim_ready handler COMPLETED** (clean data fixed the +121 crash); crash moved to the tail-called reg_init near its end. |
| r188  | Trampoline WITHOUT reg_init tail-call (sim_ready only, bx lr) | fatal NWSEL @298s, addr 0x494329→**sim_ready +121 again** | Without the reg_init tail-call path, the r187 execution order was not reproduced; the state dereference crashed again. Inconsistent with r187 → the crash depends on message/order, not just code. |

## Key discovery

**r183 proved the custom modem's RF chain is functional**: the L1 scanned,
found a cell, synchronized, and reached the PRACH (random access) stage.
This has never happened before on any custom build.

## Key addresses (r180_base.elf)
```
nwsel_main dispatcher                0x488B30
  reg_init dispatch (msg 0x5296)     0x488D7C: MOV R0,R4; BL reg_init
  sim_ready dispatch (msg 0x54A)     0x488E36: LDR R0,[R4,#8]; BL sim_ready
nwsel_ctrl_sim_ready_ind_handler     0x4942B0 (982B)
nwsel_ctrl_reg_init_req_handler      0x493F9C (786B)
nwsel_check_imsi_validity            0x491690 (86B) [patched: always true]
nwsel_global_ptrs (16B)              0xF32D811C (RAM)
  +0  main state struct ptr          → handler uses R4, derefs up to +0x8BD
  +8  aux ptr (dword_F32D8124)       → R10
  +12 aux ptr (dword_F32D8128)       → R7
EPHY_TX_PRACH_Config                 0x1EA220 (284B) [nop'd; body = trampoline cave]
EPHY_RF_READ_NVRAM_DATA_ALL          0x1E9DDC (536B) [fully stubbed r186+]
ephy_read_nvram_rf_by_band_data      0x1E9CE4 [stubbed r185+]
```

## The wall (round 188 analysis)

The sim_ready handler at +121 calls memcpy with dest = [nwsel_global_ptrs] + 0x6D8.
If nwsel_global_ptrs (or the struct it references) is NULL/uninitialized, the memcpy
data-aborts. `nwsel_select_context()` runs before every dispatch and should initialize
it, but in the dead-SIM boot the initialization chain may be incomplete.

## Next (r189)
Controlled nwsel_select_context initialization experiment:
1. Reverse nwsel_select_context to determine the structure layout and what it sets.
2. Identify which of the 4 pointers at 0xF32D811C are NULL at the crash moment.
3. Add minimal initialization (only what the +121 dereference needs).
4. If the same crash persists → STOP flashing; switch to offline analysis.
