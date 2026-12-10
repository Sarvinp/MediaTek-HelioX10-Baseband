# Round 200 — sentinel patch: SIM task neutralized at the source (modem-ver-200)

## The bug that almost shipped
- opencode's r200 wrote **0x0F0F0F0F** into SIM/SIM2 config create-fn fields
- walker compares against **0xF0F0F0F0** (`cmp.w r3,#0xF0F0F0F0; beq` @0x6A3BB8, keystone-verified)
- wrong constant → compare never matches → `blx r3` jumps to 0x0F0F0F0E → fatal at boot init
- caught because user asked to SEE the sentinel rows; dump showed 0 rows matching 0F0F0F0F
- my earlier audit also missed it (truncated hex display cut off the distinguishing byte f0/0f)

## r200b (corrected)
- md5 a7210d30c89af97d5584985ba7bd3cb5, built from opencode's r200 with both create fields fixed to F0F0F0F0
- diff vs r198 = exactly 18 bytes: 0x37F414..0x37F41D (kal_enque_msg NULL-TCB branch to clean error return) + 0x6D0DAC + 0x6D0DC4
- both SIM rows verified: create_fn field now equals walker's skip sentinel

## Mechanism (verified end-to-end in disasm)
1. `stack_init_comp_info` walker @0x6A3BB6: `ldr r3,[r4,#0x10]; cmp.w r3,#0xF0F0F0F0; beq skip`
2. skip → row's whole 0x2C task_info entry was pre-zeroed @0x6A3B56..0x6A3B72 → TCB field (+0x14) = NULL forever
3. sends to SIM resolve to NULL TCB → kal_enque_msg's existing cbnz r0 check @0x37F412... plus our hard branch @0x37F414 → b 0x37F4BE (movs r0,#2; pop) → clean error return
4. 48 other rows already use this exact sentinel — framework-native dead-task state, all consumers tolerate it

## Key facts pinned this round
- table: sys_comp_config_tbl @0x6D0ACC, 112 rows × 0x18B, fields [0]=name str, [4]=desc, [8]=prio/q, [C]=stack, [0x10]=create_fn/sentinel, [0x14]=flags
- SIM=row 30, SIM2=row 31; create fn 0x4E0148 trampoline → stores sim_handler_info (task_main=0x4E0161, process_init=0x4E0129)
- TCB = per-task runtime struct (stack, prio, msg queue); config tbl = static boot-time description. We patch the config table.
- task_created @0x380614 gates on entry[+0x1C]; zeroed entry → treated not-created everywhere

## Status
- r200b built + audited, NOT flashed (awaiting user go)
- phone on r198 (785c9e9f); rollback ladder: r198 → stock
