# ROUND 180 — Clean build + ROM-embedded table guards
## Builds: r180, r180b, r180c, r180d, r180e, r180f
## Parent: modem-ver-178 (off-by-one fix) | Next: modem-ver-181

## What was done
- Clean full rebuild on server (not incremental) — same code, different data packing
- r180: Band1 dye test (all loads → Band1 tables) → crash CHANGED to data aborts
  → PROVES guards ARE the source path
- r180b: EVENT pointers from ROM tables (unpoisonable) → still data aborts
  → DATA pointers also poisoned
- r180c: ALL pointers from ROM tables (EVENT in cave + DATA at 0x6d1f58)
  → data abort at fault addr 0x1E9E31 = EPHY_RF_READ_NVRAM_DATA_ALL+0x53
- r180d: + TEST_CMD_SET_HANDLE stubbed → same crash (not the test handler)
- r180e: corrected off-by-one in regen stub → :135 back, data aborts gone
  → regen stub was the data-abort cause all along
- r180f: NO regen force, NO test stub, ROM guards only → :135 (0,10,1)

## Key finding
ROM code identical between incremental and clean builds.
BIN data layout differs from ELF (packed/relocated at boot).
Off-by-one in regen stub was creating `strb r0,[r4]` → ALL data aborts since r178b.
