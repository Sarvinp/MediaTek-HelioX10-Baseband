# Round 110 — r110 (Isolated Registry Test): Query Fired, Caches Still Empty (modem-ver-110)

## What happened
- r110 flashed (registry 6F07 ONLY, sender no-op). Boot: READY,
  stable, 1 known-class exception. No crashes — the isolated build
  is safe by construction.
- Query fired (trans1 via stale scripted kill attempt failed; the
  manual kill at T+~13min fired it): getIMSI chain full and visible.
- Answer: GENERIC_FAILURE — CIMI 3-tier all empty. my_imsi/EMM/SMU
  caches did NOT get the digits from the registry read alone.

## Conclusion (single-variable test complete)
- Registering 6F07 in usim_ef_info does NOT cause the driver to
  read it into the caches our CIMI probe sees. The registry is a
  metadata table (access-type/path resolution), not a read-list.
- The read must be REQUESTED by someone. With all safe request
  routes consumed (r97 sender unsafe; L4C route crashes handler on
  raw shape; SMU enum dead; PHB task protection), the remaining
  lever is the READOUT side: read the data the PHB task already
  reads every boot (phonebook PBR walk files) — but 6F07 is not
  among them.
- NEW ANGLE for next round: usim_ef_info consumers — find who
  walks this table and what triggers reads per entry; maybe an
  AT command can address a file by its registry INDEX safely
  (AT+CPBR/CRLA-style raw access through L4C with the proper enum
  derived FROM the registry), i.e. use the driver's own addressing
  instead of guessing index 23.

## State
- Phone: r110 + v4, READY, stable. No crashes this boot.
- Server: r110 committed.
