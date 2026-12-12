# Task-map off-by-one hypothesis (2026-12-12, session close)

ROM string diff (stock r253 vs evx01, 7,679-symbol sets): only 4 noise
substrings differ — **no new task name exists in EVX01's ROM or .data.**

Combined with the mod_task_g evidence (every task index +1 from the first
entry, no new name anywhere), the sharper reading: the task-ID→index map is
**shifted by one** — not a new task, but a mis-generated mapping. Every task
( incl. SIM) then resolves the WRONG index for its stack/queue/identity
lookups — a direct mechanism for the KAL stack_system_error(521) attributed
to the SIM task, consistent with every elimination this session.

Next session (build server was unreachable — VPN down — push pending):
1. Restore server access; push this note + the correction lineage.
2. Find GLOBAL_TOTAL_CREATED_TASK_NUMBER's definition and the task-ID enum
   generation (service/config/src/hal/task_config.c and its headers) — the
   off-by-one's source is a build-config diff in that generation.
3. Compare the FIRST entries of mod_task_g precisely (stock starts -1/0,
   evx01 starts 0/1): if confirmed an off-by-one map, the fix is a one-word
   correction in the build config (or a +1 adjustment patch in the table's
   init image — an 8-byte data patch, the byte-law class we know).

Local artifacts: this note; live state r11 + stock DB unchanged.
