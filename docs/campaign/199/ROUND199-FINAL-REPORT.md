# Round 199 (final) — r199c flashed: crash MOVED INTO OUR CAVE; sender-hunt next (modem-ver-199)

## Flash + result
- r199c (c00cf971) flashed at ~11:00, md5 verified on device, reboot.
- Boot OK; **muxd running**, rild stopped, SIM NOT_READY.
- Crash loop CONTINUES — but at a NEW address: `fatal code 2 = 513613 = 0x7D64D` every ~4.2 s.
- 0x7D64D = **inside our own cave** — precisely the SECOND `ldr r3,[r4,#0x4c]` (0x7D64C), the
  post-`bl` reload. The original site 0x37F481 never fires: **the hook works, the guard's first
  check passes, and the identical logical instruction still faults.**

## What this proves
1. `[r4,#0x4c]` at first read is **≥0x00800000 (valid-looking)** — guard1 passes.
2. The callee `0x482f68` = `QUF_Queue_Information+235` is a 4-instruction leaf (`ldr ldr udiv bx lr`)
   that does NOT touch r4 — so r4 is not clobbered by the bl.
3. Yet the second read of the SAME `[r4,#0x4c]` faults ⇒ either the value is a valid-looking pointer
   into an UNMAPPED region (guard threshold too permissive), or something asynchronous (IRQ/frame)
   alters the TCB between the two reads.
4. Vector-table red herring: the CCCI1-DUMP 0x020 block decodes to ISR entries
   (Undef/SWI/Prefetch/Data_Abort ISR @0x517Cxx, INT_*, etc.) — not the crash registers.
5. No fresh MD EX dump is persisted (`Dump MD EX log disabled`; /data/aee_exp only has Oct-25 KE
   kernel dumps). Register-level truth is not retrievable without enabling MD EX logging.

## Decision — stop guarding, start identifying the sender
Two pointer-guess builds (r199b NULL-check, r199c range-check) both failed the same way. The
victim-side approach is exhausted; patch the SOURCE of the message instead:
- `do_send_msg @0x37DCF1` (268B) and `do_send_msg_adt.isra.0.constprop.2 @0x37DDFD` (232B) are the
  two real senders that reach kal_enque_msg.
- r199d plan: wrap do_send_msg — validate the DESTINATION module/task id before dispatch; if the
  destination is the never-spawned SIM task, drop the message and bump a counter in spare TCM.
  Module-id semantics instead of pointer heuristics.
- Alternative under consideration: enable the MD EX log (kernel boot arg / ccci_mcd debug) to get
  the actual faulting r4/DFAR once, then decide.

## State
- Phone: r199c (c00cf971), crash-looping every ~4.2 s, muxd flaps, rild stopped, no bars.
- Rollback ladder intact: r198 (785c9e9f) → r199b (75385e11) → stock (60ec997c).
- Artifacts: make_r199*.py, all images, this report in modem-ver-199/.
