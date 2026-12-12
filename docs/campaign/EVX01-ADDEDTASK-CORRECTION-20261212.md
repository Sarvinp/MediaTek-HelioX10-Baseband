# Correction + task-enum status (2026-12-12, close of session)

Correction to EVX01-ADDEDTASK-20261212.md: the 35-byte Application_Initialize
diff @+0x29c is IN THE FUNCTION'S LITERAL POOL (pointer shifts, like the other
"9-byte" diffs) — NOT an added task-creation call. Retracted.

Still real and unexplained:
- mod_task_g (task-ID→index map) init image: every task index +1 in EVX01
  (214/2112 bytes) — the compiled task ENUM has one more entry.
- .data is +10,456 B; the .data ASCII name sets differ only by build-ID
  strings (LCSH6795_LWT_L_HW / MP LCSH6795_LWT_L) — task names are runtime-
  registered from ROM string constants, so the extra task's name is not in
  the .data init image.

Next session's opening moves:
1. ROM .rodata string diff (stock vs evx01) for new name-like strings → the
   added task's name → the enabling #ifdef.
2. The task enum headers in the tree (service/config/src/hal/task_config.c
   uses GLOBAL_TOTAL_CREATED_TASK_NUMBER; find its definition + the task
   list that generates the enum).
3. Then: either disable the extra feature (rebuild) or reconcile the SIM
   task's stack/queue config with the shifted numbering.

Live state: r11 (md5 dd2a931b) + kit-pinned stock DB (5353d505).
