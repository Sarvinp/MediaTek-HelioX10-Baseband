# Round 150 — Evidence audit: "AT+CIMI works" is UNPROVEN on
# r97; the gate may be the MD's AT response path (modem-ver-150)

## What was tested (all root-side, no flash)
1. Your old logs: full-workspace AID scan — only PKCS#15 AID
   (a00000015141434c00, SW 9000, channel 2 SUCCESS on r101).
   No ADF-USIM AID anywhere.
2. Live mtkrild memory: full process RW dump (65MB, every rw-p
   region) — NO dispatch table with .text pointers exists
   anywhere in the process. MTK dispatches requests via
   AT-command descriptor tables (the 'create request 115' log)
   built at runtime from strings — not C function pointers.
   The GENERIC_FAILURE therefore = its AT exchange failed.
3. CRITICAL AUDIT: gsm.sim.ril.mcc.mnc = 'modem_error' — that
   property is written by rild's own readMccMncForBootAnimation
   which sends **AT+CIMI** through the mux. It FAILED. So the
   earlier belief "AT+CIMI returns digits on r97" is now
   UNPROVEN — the r125-era cimi_readN.sh evidence predates the
   current rild-exclusive ttyC1 state.
4. Direct ttyC1 test now: open OK, WRITE OK (AT+CIMI injected
   into the mux), READ 'busy' (rild holds the read side; it
   consumes any response). Injection risks corrupting rild's
   mux frames — stopped after one probe. SIM state unaffected
   (READY).
5. rild-debug socket: accepts our writes silently (no kill,
   clean EOF) — it IS the supported debug entry (radiooptions
   binary is missing from this build, but its protocol is just
   [int32 requestId][int32 arg] on rild-debug with responses to
   the framework). Needs protocol study, not guard bypass.

## Corrected model of the blocker
The MD's AT-side may not be answering AT+CIMI at all on r97
(either the custom AT handler's response path is broken, or the
command is routed to a dead task — consistent with the whole
r114-r133 arc: the SIM-task substrate was stripped from this
build). If the MD can't answer CIMI, NO amount of rild/
framework patching will produce the IMSI — the fix must be in
the MD (stock image route or an AT-path repair in the custom
build).

## Next-session fork (two cheap experiments, no flash)
A. rild-debug protocol: replicate radiooptions' exact byte
   sequence (AOSP: 2×int32) for RIL_REQUEST_GET_IMSI and watch
   logcat for what rild does — pinpoints whether rild sends an
   AT command and what the MD answers.
B. ttyC1 read side: instead of injecting, take a PASSIVE packet
   capture of the mux (gsm0710 frame logger via /proc or a
   root strace of mtkrild's reads — strace absent; use
   /proc/<pid>/fd + ftrace?) to see whether ANY AT+CIMI reply
   ever flows on r97.
If both show the MD silent to CIMI → the AT response path in
the custom build is dead → stock-image route becomes the only
 IMSI source (revive with the 2-nop base + caller hunt for 387).

## State
- Phone: r97 READY, sim READY, no flash this round.
- Artifacts: mril-text-live.bin, mril-rodata/-data live dumps,
  mril-rw-all.bin (65MB full RW space), maps, dispatch-hunt
  scripts, r146c5/c6 dexes.
