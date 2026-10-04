# Round 101 — Pointer Hijack ALSO Crashed: the Handler Is ARM Code (modem-ver-101)

## What happened
- r101 (pointer hijack @0x40fae0 → thumb stub 0x6a74b7) flashed.
- Crash at T+9min: undef instr, fatal code2 = 0x6a74bf = our stub's
  OWN ldmia (valid Thumb) — SAME signature as r98.
- Rolled back to r97 immediately; phone stable.

## The conclusion both crashes force
- Two independent hook mechanisms (entry B.W and pointer rewrite),
  both crashed at VALID Thumb instructions of ours, offender L4
  (PHB task) both times.
- Original handler value 0x0040f095 (bit0 set) yet crashes prove the
  CPU arrives in ARM state: the caller must consume the pointer via
  a non-interworking branch (ARM 'ldr pc' / 'mov pc'), which IGNORES
  bit0. The handler at 0x40f094 is ARM CODE (its prologue e92d 4ff0
  is valid in both states — coincidence that fooled objdump's
  default Thumb decode; the r68-style map file check is the way to
  confirm).
- Our Thumb stubs can never survive that call path.

## ver-102 options
1. ARM-mode stub (write the capture stub as ARM code, pointer value
   stays even 0x006a74b6) — capture in ARM, BX (interworking) to
   0x40f095 for the real handler (bit0 → Thumb switch... but if the
   real fn is ARM, jump to EVEN 0x40f094).
2. Confirm via map file first (tool-generated mode flags) before
   building anything.

## State
- Phone: r97 + v4, stable (rolled back).
