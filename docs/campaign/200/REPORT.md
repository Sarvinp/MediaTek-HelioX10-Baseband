# Round 200 — SIM-source kill + tracer campaign (a→g): two of my bugs found, one decisive A/B result
Date: 2026-10-31 | Final state: phone on r200b (a7210d30) = documented baseline loop

## What we PROVED tonight
1. **The r199 conclusion "bad entry = SIM task" was wrong.** r200b skips SIM1/SIM2
   cleanly (sentinel f0f0f0f0 verified working) — the 3667073 loop persists unchanged.
   The garbage-TCB sender targets some OTHER module entry.
2. **The crashing context is the INITIAL task** (boot-init task) — first time the modem
   ever named an offender ("fatal error offender INITIAL"). It dies while sending:
   logger region (r200e/g) or just before (r200f, loggers NOPed).
3. **The bad TCB passes every static check**: not NULL (r199b), in TCM range
   (r199c/f), top16 in [0xF276,0xF3D7] (r200d tracer never fired). It is stale-but-
   valid-looking memory. kal_enque_msg's first deref [TCB+0x4C] returns a CODE
   address (0x37F459 → strh aborts at DFAR 0x37F481, deterministic per boot).
4. **A/B test (decisive)**: r200b (no caves) = 3667073 loop; r200g (magic-check caves)
   = prefetch loop @0x11B22B offender INITIAL. Caves causal — most likely because
   r200g is the first code to READ [badTCB+0x0C]; if the pointer targets device/MMIO
   memory, that read side-effects (bus error → async abort at INITIAL's PC).
   ⇒ Rule for next builds: NEVER touch the bad pointer before knowing what it is.

## Builds (all in this folder, all from r198 base unless stacked)
| build | md5 | change | result |
|---|---|---|---|
| r200  | 9ef27be9 | SIM skip + NULL guard, **wrong sentinel bytes** (0F0F0F0F) | walker EXECUTED 0x0F0F0F0F → boot fatal (code1=3 @0x6A3BD3) — my bug |
| r200b | a7210d30 | sentinel fixed (f0f0f0f0) | **CURRENT ON PHONE.** Boot blx crashes gone; loop = 3667073 (r198-identical). SIM provably not the culprit |
| r200c | d332e7a9 | + TCB tracer (do_send_msg) — **clobbered r1** (ILM arg) | invalid data: new wild aborts 0x7003A4B7; tracer never fired = do_send_msg TCB passes range checks |
| r200d | 9a3b6fca | dual tracer, r1-safe | tracers silent (no 0x1000xxxx/0x1100xxxx) → bad TCB is stale-but-in-range |
| r200e | 28f010d0 | + magic "TASK" check @TCB+0x0C (both senders) | NEW prefetch loop 0x11B22B, offender INITIAL (hidden arg bug: see r200g) |
| r200f | c28a86bc | r200e + both logger bls NOPed | prefetch moved to 0x37DD1D — abort tracks INITIAL's send region |
| r200g | dff95984 | magic caves with r2/r3 FIXED (set before every branch) | same prefetch loop as r200e → arg bug wasn't the cause; caves/pointer-read is |

## My bugs this round (owning them)
1. **Sentinel byte-order** (r200): wrote 0x0F0F0F0F LE bytes for a 0xF0F0F0F0
   comparison → modem executed the garbage. Fixed in r200b after one flash cycle.
2. **r1 clobber** (r200c tracer): `lsrs r1, r0, #16` destroyed the ILM argument.
   Invalidated r200c's data. Fixed in r200d.
3. **r2/r3 NULL-path corruption** (r200e/f caves): cbz skipped the arg setup →
   kal_enque_msg got garbage r2. Found via disassembly audit; fixed in r200g.
   (Then A/B showed the loop persisted even fixed → the deeper cause is the
   pointer-read side effect, not the args.)

## Technical map gained tonight
- Master task table: sys_comp_config_tbl @0x6D0ACC, 112 entries × 0x18,
  init fn @+0x10 (0xF0F0F0F0 = skip), SIM1/SIM2 = entries 30/31.
- Module table: task_info_g @0xF37C4ED4 → runtime alloc (0x1340 = 112×0x2C);
  entries: +0x10 task handle, +0x14 TCB/queue ptr, +0x18 queue-storage,
  +0x1C alive handle, +0x20 create fn, +0x24 ext.
- Walkers: stack_init_comp_info @0x6A3B08 (fills table, calls init fns),
  stack_init_tasks @0x38062C (spawns via entry[+0x20]).
- Task liveness: KAL TCB magic "TASK" (0x5441534B) at TCB+0x0C
  (kal_get_task_status @0x37FF68).
- sim_create @0x4E0148 = 12-byte stub returning sim_handler_info ptr (0x734080);
  sim_task_main @0x4E0160 exists; MOD_SIM1 evidence = 0x66 (subs in nearby code).
- DFAR-vs-PC reinterpretation: r198's code2=0x37F481 = DFAR of
  `strh r0,[r3,#0x28]` with queue ptr 0x37F459 (code region), not a PC.

## Next session (priority order)
1. **Enable MD EX logging** ("Dump MD EX log disabled" appears in every report —
   find the ccci control; full registers end all tracer guessing).
2. **Instrument dest_id WITHOUT touching the TCB**: stash ILM+2 (dest module id)
   at the very top of do_send_msg into a fixed TCM word + assert through the
   0x305 path (which is proven safe — it runs in r200b's error path).
3. **A/B the SIM skip alone**: r198+skip (no NULL guard) vs r198 — establishes
   whether the skip changes the loop at all (r200b suggests no).
4. Re-evaluate: if the bad entry belongs to a task INITIAL talks to at boot,
   dump INITIAL's send targets via mod_task_g @0xF2771B94 enumeration.

## Files
make_r200.py … make_r200g.py, r200…r200g .img, REPORT.md (this file),
analysis scripts (find_module_table, trace_module_chain, find_sim_task_spawn,
r200_find_create_table).

## Rollback ladder
r200b (a7210d30, ON PHONE) → r198 (785c9e9f) → stock (60ec997c)
