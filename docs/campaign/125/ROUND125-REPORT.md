# Round 125 — r124: NEW abort signature — sim_get_ps_info ran and its
# internal state broke (modem-ver-125)

## What happened
- r124 flashed (resurrected sim_get_ps_info + index-15 read).
- NEW abort signature: data abort code2 = 0x70038F60 (was
  0x4000109). 0x70038F60 is a RAM address — the function RAN (past
  its entry), built its local paras (construct_int_local_para calls
  visible in disasm), and later dereferenced a struct member whose
  value came from an UNINITIALIZED global — because sim_get_ps_info
  expects state that only exists after proper SIM task initialization
  (its msg queue registration, peer table, PS context) which happens
  only when the SIM task calls it during legacy init.
- Calling it from try_fill (L4C/RMMI context) = its internal
  context pointers are NULL → abort at 0x70038F60 (NULL+offset).
- Rolled back to r97; phone recovering.

## Analysis: dead code is dead for a reason
sim_get_ps_info isn't just "uncalled" — its required setup (task
context, queue registration) happens in sim_initialization's legacy
path BEFORE the call. Resurrecting the call without the setup =
guaranteed fault. Establishing THAT setup = reimplementing the
legacy 2G SIM init sequence = deep, multi-round work.

## Decision matrix update
- OPTION 2 (deeper RE): now estimated at reimplementing legacy SIM
  init context — weeks-scale, uncertain.
- OPTION 1 (NVD restore + stock readout): one careful session,
  backups taken first; stock image + stock NVD = known-good pair;
  AT+CIMI output = digits.
- RECOMMENDATION FLIPPED: Option 1 is now the pragmatic route.

## State
- Phone: rolled back to r97 (booting).
