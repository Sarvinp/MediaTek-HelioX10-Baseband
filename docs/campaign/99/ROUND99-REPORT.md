# Round 99 — Crash Forensics: Code Verified Clean; Cause Narrowed to Execution State (modem-ver-99)

## Forensics performed (fresh ELF, the r98 build)
- htc_cnf_entry_stub (12B): CORRECT — push, bl, replay push{r4,r5,lr},
  sub#20, placeholder b.n (pack-rewritten to 0x3d0958).
- htc_phb_entry_stub (26B): CORRECT — push r0-r3/lr, mov r0,r1, bl
  capture, ldmia, replay stmdb/mov r8,r0/sub#36, b.w → 0x40f09c
  (pack-verified by decode).
- htc_phb_cnf_capture: clean code; fault addr 0x6a745d = the cbnz
  at 0x6a745c with Thumb bit — a VALID T1 instruction in the ELF.
- Pack asserts all passed (byte-identical at all fixed hook sites).

## Remaining hypothesis (unproven, stated honestly)
- Undefined-instruction at a valid Thumb instruction most plausibly
  means the CPU decoded that address in ARM state — an interworking
  error on some branch INTO our region, or the PHB task's stack was
  already corrupted when our stub ran (our push/ldmia replay is
  stack-neutral, but we run before the handler's own frame setup —
  if the caller reached the hook via a non-standard path (e.g. the
  0x4BF cnf arrives as ILM with different ABI), r1 may not be the
  para at all and the earlier ldrh [r0,#8] on garbage could fault...
  though that would be a data abort, not undefined).
- DECISION: no more flashing PHB-hook builds until the hook can be
  validated differently — next round options: (a) make the phb
  capture a pure no-op that just increments a counter (no memory
  access beyond msg ptr store) to isolate; (b) drop the PHB hook and
  instead POLL my_imsi from the existing safe CIMI path with a
  direct read attempt via the proven r97 sender.

## State
- Phone: r97 + v4, READY, stable (safe known state).
- Server: r98 forensics committed; sources preserved.
