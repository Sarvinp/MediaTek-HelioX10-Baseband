# Round 129 — r128 (usim_initialization resurrection): NEW abort 0x70038f60 = NULL+offset inside USIM init context (modem-ver-129)

## Result
- r128 flashed; TWO data aborts @0x70038f60 at T+11.9/T+12.7min —
  the SAME signature as r124 (sim_get_ps_info resurrection).
- usim_initialization RAN (past entry — the abort addr is a RAM
  struct deref, consistent with init progressing into its internals)
  and faulted dereferencing uninitialized context: the SIM task
  environment (msg queues, control blocks, peer registrations)
  that usim_initialization expects was never built because the
  task's own setup path never ran in this build.
- Rolled back to r97; phone recovering.

## The structural conclusion (final for this architecture)
Both resurrections (sim_get_ps_info r124, usim_initialization r128)
fault the same way: the legacy init functions require the SIM task's
own initialization infrastructure (task control blocks, queues,
peer tables) that is NOT BUILT in this modem image. The entire
legacy SIM subsystem — init functions AND their setup — was cut.
Resurrecting leaf functions without the substrate cannot work; the
substrate itself (sim task main loop / init dispatcher) is what was
removed from this build configuration.

## Honest bottom line for the MD-side approach
Reviving the MD's internal card stack = reconstructing an entire
subsystem the vendor deliberately stripped. Not incremental; a
rebuild. The remaining viable paths:
1. NVD restore + stock image readout (stock image HAS the full
   subsystem; needs its NVD environment)
2. AD-side AID injection (need real AID: read EF_DIR via working
   SIM_IO from MF path using a root helper app with RIL access)
Both remain open. Phone safe on r97.

## State
- Phone: r97 rollback in progress (booting).
