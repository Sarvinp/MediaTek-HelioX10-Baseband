# Round 149 — Your old logs GAVE US the card's working AID path;
# rild client-guard mapped; next = mtk-ril patch (modem-ver-149)

## From YOUR radio_extract.txt / r101_test.txt searches
- No ADF-USIM AID in your logs (searching ^A0 misses mid-line
  matches; I re-scanned all D:/htc-modem *.txt/log/md).
- BUT the r101 log captured SmartcardService (OMAPI Access
  Control init) opening logical channel with AID
  a00000015141434c00 (PKCS#15 / Access-control AID):
    requestSIM_OpenChannelWithSw: Open logical Channel:
    len = 6 90, 00  → channel = 2   ← SUCCESS (SW 9000!)
  → The logical-channel machinery WORKS on our custom MD.
  The 6A82 failures were the framework's garbage CardStatus AID.
- The USIM ADF AID was NEVER logged anywhere on this device —
  confirmed after full-workspace scan.

## Runtime socket experiments (all root, no flash)
- /dev/socket/rild (main): connect OK; SIGKILL on request write
  (MTK anti-rogue-client guard kills unknown clients).
- /dev/socket/rild-debug: full write ACCEPTED (no kill!),
  silent EOF. With a parallel listener on 'rild', the listener
  got killed after trigger → guard kills any non-framework
  client once it's recognized.
- /dev/socket/rild-atci: killed (guarded too).
- Live mtkrild memory dump WORKS (root): /proc/11439/maps read,
  .data (0xf7390000, 12KB) dumped. Dispatch tables found but
  they're group tables (21-entry SIM group contains
  requestSimReset), NOT request-indexed. The full request→
  handler mapping is built at runtime across several tables.
- OMAPI route: SmartcardService (org.simalliance) RUNNING, but
  binding from app_process = AMS kills the unregistered process.

## The single remaining step (next session)
The mtk-ril.so GET_IMSI gate patch:
1. Live-dump mtkrild .text (r-x range via /proc/pid/mem), find
   handler[11] (GET_IMSI) by tracing the runtime dispatch
   structure from the dumped .data (group tables + RIL_register
   time construction), or by finding the GENERIC_FAILURE return
   constant (RIL_E_GENERIC_FAILURE = 34? value 0x22 = 'E'
   seen in .rodata at 0x5382c region is ASCII, but RIL error
   34 = 0x22 → search code for `mov r0,#34; b` patterns near
   IMSI-ish strings).
2. NOP the gate → flash mtk-ril.so (kills rild only, no modem
   reboot, instant rollback with the .orig in modem-ver-61).
3. Framework's own GET_IMSI retry → AT+CIMI → digits → mImsi
   set → radio on → registration → BARS.

## State
- Phone: r97 READY (untouched). setenforce=1, testsim=0.
- Artifacts: mril-data.bin (live .data), mril-maps.txt (maps),
  r146c6 dex (listener+trigger client).
