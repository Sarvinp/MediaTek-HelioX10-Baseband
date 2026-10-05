# Round 118 — r117 Data Abort in smu handler body; Rolled Back (modem-ver-118)

## What happened
- r117 (header-window dump) flashed. Data abort @0x3d096d =
  smu_sim_read_cnf_handler +0x18 — the ORIGINAL handler body, same
  as r104/105. No M-style dump marker fired.
- Rolled back to r97; phone recovering.

## Analysis (this closes the L4C-raw-response route definitively)
- The abort at +0x18 with OUR raw-shaped 0x4BF response arriving at
  the handler = the handler's own code dereferences a field that's
  invalid for our message shape. Our capture/dump never even runs
  (the abort happens before/during early handler code, and our
  entry hook... note: r117 KEPT the r90 entry hook + capture; the
  abort occurring at +0x18 means the hook DID run (capture guarded,
  no dump assert because seq logic dumps only lrsp-impl side) and
  passed control to the original body, which aborted on OUR message.
- CONFIRMED: raw-shaped 0x4BF responses CRASH smu_sim_read_cnf_
  handler. r104/105/117 all consistent.
- => the l4c_send_msg_to_sim raw route is DEAD as a readout channel
  (response crashes the MD). Only enum-valid requests are safe —
  and none of them carries IMSI data for USIM.

## Where this leaves the campaign (full honest map)
- Every MD-internal read/response channel for raw 6F07 is either
  dead, walled, or crashes. 10 rounds of mechanism attempts (r103-117
  variants) all reduced to this.
- The ONE route never tried end-to-end: **stock-image readout** —
  boot the STOCK modem image (which reads IMSI fine for the
  framework), let IT read the IMSI from the card, and capture the
  digits at the rild/logcat level (AT+CIMI works on stock because
  the stock rild/MD pair implements it). Then hardcode into our
  custom image (the r86 'option 3' last resort — now justified by
  exhaustion of in-tree routes; the digits are card data, constant
  per SIM).
- User decision needed: this flashes the STOCK image briefly (safe —
  it's the factory image), captures AT+CIMI output, then reflash
  custom r97/r110-line with the digits embedded.

## State
- Phone: rolled back to r97, READY after boot.
