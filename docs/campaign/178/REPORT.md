# ROUND 178 — Stock DATA restoration + bypass decode + builder guards
## Builds: r178, r178b, r178c, r178d, r178e, r178f, r179, r179b-e
## Parent: modem-ver-176 (r175-r176d) | Next: modem-ver-179

## What was done
- r178: server build with 13 stock DATA tables + B38 size fix
- r178b: + forced NVRAM regen (had off-by-one bug — all data aborts!)
- r178c: SAFE=Band1 tables → crash moved to :92 (SubFreq bound)
- r178d/e: Set0-source helpers → data aborts (off-by-one bug)
- r179b: unconditional Set0 loads → :135 back (Set0 also poisoned!)
- r179c: instrumented assert → table=0xF279124C, evt=12
- r179d: bypass EVT guards added
- r179e: corrected TX families (EVENT/DATA were swapped)

## Key findings
- Both base AND Set0 pointer arrays get poisoned at runtime
- Bypass loop has off-by-one: reads descriptor[4] (OOB) — harmless (zero-len memcpy)
- TX loop EVENT/DATA register assignment was initially reversed

## Bug found: off-by-one in regen stub
Symbol addresses have thumb bit (odd). Writing patch at odd address
shifted all bytes by 1, creating `strb r0,[r4]` → data aborts.
Fix: `addr & ~1` before ALL binary patches.

## Crash ladder
| build | crash |
|---|---|
| r178/r178b | :85 (0,6,0) seq=0 |
| r178c | :92 (0,6,18800) SubFreq |
| r178d/e | data abort (off-by-one bug) |
| r179b-e | :135 (0,10,1) Set0 also poisoned |
