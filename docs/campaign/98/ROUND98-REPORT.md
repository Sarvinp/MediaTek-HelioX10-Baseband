# Round 98 — PHB Entry Hook CRASHED; Rolled Back to r97 (modem-ver-98)

## What happened
- r98 = full patch set + NEW phb_IO_sim_read_cnf entry hook (the
  "watch the right room" fix). Built after several source repairs
  (heredoc-corrupted asm strings — 3 rounds of escaping fixes; dummy
  htc_phb_resume for the linker; stub layout offsets verified in ELF).
- All 5 branch patches decode-verified. Flashed.
- CRASH at T+12min: exception type(1) UNDEFINED INSTRUCTION,
  fatal code2 = 0x6A745D = inside htc_phb_cnf_capture (our code!)
  in the PHB task (offender L4). MD reset loop (2 exceptions).
- ROLLED BACK to r97 immediately. Phone recovering.

## Root cause analysis (for next session)
- The capture function itself faulted mid-execution at +0x21.
- Suspicion: my earlier "repair" of the r90 asm-string corruption
  changed htc_cnf_entry_stub's semantics subtly, and/or the constprop
  of scan_for_imsi in the phb build produced bad code at that
  address, or the phb stub's replay sequence corrupts the stack for
  the PHB task's frame layout (36B sub vs smu's 20B — phb handler
  uses stmdb of 11 regs; our push {r0-r3,lr} + replay should be
  fine, but the mov r0,r1 pass-thru happens AFTER ldmia restores
  r0 — the capture gets r1 at entry, but then replayed 4680 mov
  r8,r0 uses ORIGINAL r0 — correct... needs fresh eyes).
- LESSON (owning it): the "repair" edits to the smu stub strings were
  made under time pressure this session and were NOT re-verified
  against the r90 disasm before building r98 — the crash is likely
  mine. Next round starts by diffing both stubs' disasm vs r90's
  known-good layout, byte by byte.

## State
- Phone: rolled back to r97 (stable known state), rebooting.
- Server tree: r98 sources committed for forensics.
