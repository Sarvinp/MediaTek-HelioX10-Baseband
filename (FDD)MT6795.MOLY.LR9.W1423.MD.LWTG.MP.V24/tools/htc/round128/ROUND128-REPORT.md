# Round 128 — PARADIGM SHIFT: The Entire SIM Init Subsystem Is Dead Code (modem-ver-128)

## The structural discovery
All three card-initialization functions are **unreferenced dead code**
in this build:
```
sim_initialization   @0x4e3d45  — 0 BL sites, 0 ptr refs
usim_initialization  @0x4eff69  — 0 BL sites, 0 ptr refs
isim_initialization  @0x4f10f5  — 1 ptr 'hit' = byte coincidence in code
```
**The MD's SIM initialization subsystem never runs at all.** Nothing
reads EF_DIR (→ the 6A82 garbage AID), nothing establishes the
file-info context (→ r103-122 crashes), nothing triggers the driver's
6F07 read (→ empty caches). One root cause above every symptom.

## Why it never got noticed
The AD side (Android + MTK RIL) drives card access through RIL
requests (SIM_IO, OPEN_CHANNEL) — those work enough for ICCID/CPIN.
The MD's *own* card stack sits dormant. Every MD-side feature that
depends on init state was therefore always running on empty.

## r128 — the resurrection
try_fill (runs in SIM-task context, proven safe since r74) now calls
`usim_initialization(0,0)` once, then the index-15 read. Built, SHA
verified (`fb9a12dd`), committed as `e28a17c`.

## Flash test expectations
- **Best case**: USIM init completes → AID/EF_DIR/6F07 all populate
  → driver reads IMSI → CIMI answers → registration proceeds → bars
- **Partial**: init runs but faults partway (wrong context assumptions)
  → new abort signature tells us exactly which setup is missing
- Rollback to r97 ready as always.

Phone: r97 READY. Awaiting flash (say go) — this is the most
fundamental fix of the entire campaign.
