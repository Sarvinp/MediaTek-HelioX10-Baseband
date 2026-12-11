# Round 100 — ROOT CAUSE OF R98 CRASH FOUND: ARM-State Veneer (modem-ver-100)

## The chain of discovery
- phb_IO_sim_read_cnf has NO BL and NO B.W references — it's called
  via a POINTER at 0x40fae0 (veneer/GOT entry, value 0x0040f095).
- The caller dereferences 0x40fae0 and branches through an
  interworking veneer — arriving at the function in ARM state, where
  the real prologue (e92d 4ff0 stmdb) handles the state switch.
- r98 overwrote the first 4 bytes with a THUMB B.W — decoded as ARM
  = undefined instruction at 0x6a745d when the crash cascaded into
  our capture region. All forensics observations now explained:
  valid Thumb code, fault 'inside our function', offender L4.

## ver-100 fix (surgical, zero code-semantics change)
- DON'T touch phb_IO_sim_read_cnf's code at all.
- Rewrite the 4-byte POINTER at 0x40fae0 → 0x006a7495 (our stub,
  thumb bit set). Caller's existing BX keeps interworking correct.
- Our stub: capture(para) then jump to the REAL 0x40f095 (thumb) —
  no entry-bytes patched, nothing to replay except nothing at all:
  stub just calls capture with r1 and tail-calls the original.
  Stack: neutral (push/pop + b.w to 0x40f095|1 with r0..r3 intact).

## State
- Phone: r97 + v4, READY, stable. No flash this round (analysis).
