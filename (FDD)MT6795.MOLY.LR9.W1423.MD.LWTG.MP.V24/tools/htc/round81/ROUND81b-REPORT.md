# Round 81b — Query Trigger Fully Exhausted This Boot (modem-ver-81)

## Test matrix executed (r81, all disasm-verified, stable)
- 8 phone-process restart cycles + 1 full reboot, logcat cleared before
  each window, watching for 'querying IMSI'/'GET_IMSI'
- RESULT: **0 queries fired**. The framework's SIMRecords loaded with
  'imsi = null' persistently — the one-shot IMSI query now appears
  fully suppressed by the cached absent-records state (telephony
  provider persists SIM state by ICCID across reboots on this build).

## What this means
The r81 mechanism (EMM instance direct-read + 3-source fallback) is
armed and harmless — but UNTESTABLE via the framework on this phone
until the query fires. The query suppression itself is a NEW blocker
sitting BETWEEN our machinery and the money shot.

## Options for next session (ver-82)
1. Clear the framework's persisted SIM state:
   - `settings put global airplane_mode_on 1` + proper radio restart
     via `am broadcast` DIDN'T work before; instead try:
   - TelephonyProvider wipe (needs root sqlite access to
     /data/data/com.android.providers.telephony) — delete the SIM
     record row for this ICCID → framework re-probes fresh
2. OR bypass the framework gate entirely: the MD-side CIMI answer can
   be VERIFIED without Android — via the ATCI/muxd port if we can get
   one response... (blocked before), OR via gdbserver on rild with a
   memory-read of the EMM instance — gdb can't read MD RAM. MD RAM
   read path: /dev/mem via ccci mdsys? Not mapped.
3. Recommended: option 1 (telephony provider row wipe) — pure AP-side,
   reversible (provider rebuilds), and directly targets the suppressor.

## State
- Phone: r81 + rild v4, READY, stable, 0 exceptions
- The full chain remains armed and awaiting one query
