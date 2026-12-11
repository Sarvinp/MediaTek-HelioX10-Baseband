# Round 148 — The GENERIC_FAILURE gate is rild-side; located the
# exact fight for next session (modem-ver-148)

## New hard facts (from live probing)
1. `su 1000` binder access confirmed working — but **no IMSI in
   ANY of the 40 iphonesubinfo transactions** (ICCID yes at
   txn 10/11, masked IMEI at 1-3). The framework never had it.
2. The framework DID attempt the IMSI load: logcat shows
   `Exception querying IMSI: CommandException: GENERIC_FAILURE`
   — rild ANSWERED with an error (not a hang). The gate lives
   in mtk-ril's GET_IMSI handler (request 11), NOT in the
   framework.
3. `AT+CIMI` string in mtk-ril belongs to
   `readMccMncForBootAnimation` — the GET_IMSI handler uses a
   different command or checks state BEFORE issuing it.
4. Raw RIL socket killed on write (MTK guard). phoneEx txn1
   hangs — avoid. `phone` txn 31/34 respond (radio toggles).

## The precise fight (next session)
Find mtk-ril's GET_IMSI request handler and remove its pre-gate:
- dispatch table: RIL_Init builds s_request_handler[]; entry 11
  (RIL_REQUEST_GET_IMSI). The table is in .data of mtk-ril.so —
  dump candidate arrays, identify entry 11's function, disasm,
  find the early-exit that returns GENERIC_FAILURE (likely
  checks isUsimDetect/ CardStatus state) and NOP the gate.
- This is exactly the r68d-style one-site surgical patch, but
  on mtk-ril.so (a /system/lib file — cheap to flash, instant
  to test by killing rild; NO modem reboot needed!).
- IMPORTANT: mtk-ril.so patches are RECOVERABLE (keep
  /system/lib/mtk-ril.so.bak = orig in modem-ver-61 already).

## Why this should finally work
AT+CIMI returns digits at the MD TODAY (proven r97). The only
thing between those digits and the framework is this one rild
handler gate. Framework record machinery is otherwise ALIVE
(recordsToLoad counted down, ICCID loaded, PHB ready).

## State
- Phone: r97 READY, untouched this session (no flash, no prop
  residue). Server /tmp/mril.so + full disasm in place.
