# Round 127 — AID=6A82 Smoking Gun; AT Route Dead; Status Consolidation (modem-ver-127)

## The smoking gun (confirmed)
ALL 165 SIM_OPEN_CHANNEL attempts select AID = `6a 82` — the error
SW 'File not found' passed AS the AID. The USIM app's real AID was
never acquired (EF_DIR app-list read absent/failed in this build).
UiccCard app-open loop retries forever on garbage AID → no ADF-USIM
session → driver can't read EF_IMSI → no IMSI → no attach → no bars.

## Diagnostics attempted this round
- AT probes over ttyC1 (EAPP/ESIMAPP/CIMI): ttyC1 is exclusive-open;
  sh single-fd patterns all fail (reader must hold fd before write;
  background dd + second open = busy). ATCI daemon absent.
- The MD's own AID knowledge can't be probed without a working AT
  channel.

## Where the campaign stands (full honesty)
- The AD-side AID garbage is THE visible blocker now.
- Fixing it needs either (a) the framework to read EF_DIR correctly
  (why does it fail? EF_DIR read via the same SIM_IO that reads
  ICCID — needs investigation of the MTK RIL's EF_DIR handling),
  or (b) injecting the card's real AID into the framework (requires
  reading the AID: chicken-and-egg unless we read EF_DIR via SIM_IO
  from an app we control with root), or (c) NVD+stock readout route.
- New concrete lead for (b): if ICCID reads work via SIM_IO on the
  MF/GSM path, EF_DIR (3F00/2F00) should too — the AID garbage may
  be an MTK RIL parse bug of the EF_DIR response (compartment
  mismatch on this build). Dumping the raw EF_DIR via SIM_IO from
  a root app would give us the REAL AID to inject.

## State
- Phone: r97 READY, stable.
- No flash this round; radio-log analysis only.
