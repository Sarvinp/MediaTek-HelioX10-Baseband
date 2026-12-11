# Round 116 — DUMP RESULT: para0/1/2 = -1,-1,-1 (modem-ver-116)

## The dump worked mechanically — and the answer is stark
- r115 flashed; asserts fired (2x, filename=custom_imsi_thunk.c,
  line 4420 = our dump site); dmesg reported:
    para0 = -1, para1 = -1, para2 = -1
- ex1/ex2/ex3 = 0xFFFFFFFF each = the first 12 bytes of the
  'data' buffer are ALL 0xFF.

## Interpretation
- 0xFF-filled response = the read happened at a location with no
  programmed data — classic SIM response to reading a file that
  exists in the driver table but was NEVER WRITTEN on this card,
  OR reading with wrong addressing (transparent length beyond
  actual file → 0xFF fill), OR the response buffer wasn't filled
  by the SIM task at all (its init state = 0xFF) and the read
  silently failed upstream.
- Notably: NOT an error SW visible here — the data area itself is
  0xFF. If a status word preceded it, it'd be in the first bytes:
  first byte = 0xFF (no 0x90/0x9F SW).

## Most probable: read of UNWRITTEN region or unupdated buffer
- usim_ef_info entry 14 (6F07) is correct, but the SIM task needs
  a preceding FILE SELECT before READ BINARY; l4c_smu_read_sim_req
  presumably handles select internally... unless the driver's
  current-selected-file state points elsewhere and the response
  buffer simply was never populated for our read.

## ver-117 (decide next session, no flash tonight)
- Read the response's STRUCTURAL fields first (message header
  before data: msg_id, result field) — the result field will say
  SUCCESS vs ERROR explicitly, ending the guesswork. The result
  field in MTK SIM cnf messages sits in the local_para header
  (offset ~12-16 in the ilm/local_para) — dump THAT window
  (bytes -16..-4 relative or msg start) instead of data[0..11].

## State
- Phone: rolled back to r97, READY after boot.
