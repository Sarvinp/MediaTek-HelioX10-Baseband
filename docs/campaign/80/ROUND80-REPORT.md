# Round 80 — ISIM Route Scoped: Records Object Alive, Session Never Opens (modem-ver-80)

## Findings this round
1. The earlier OPEN_CHANNEL failures were for the CARRIER-PRIVILEGE
   applet AID (A00000015141434C = ARAM), NOT the ISIM app — a
   long-standing misread, corrected.
2. On a good cycle: USIM app session opens ('App is 0, Session is 1'),
   ISIM app reaches DETECTED, Android creates IsimUiccRecords and
   logs 'New ISIM application found'.
3. Missing link: the ISIM app never advances DETECTED -> READY —
   its OPEN_ICC_APPLICATION request (App 1) is either never sent or
   fails silently; without READY, IsimUiccRecords never loads EF_IMPI/
   EF_IMPU (which would flow over the WORKING SIM_IO channel).

## Why this matters
IsimUiccRecords loading = an IMS-related identity path that reads EFs
through the proven channel. While ISIM's EFs are identity (IMPI/IMPU),
not the GSM IMSI directly, a WORKING ISIM app session proves the
multi-app machinery — and the same fix likely unblocks the SIM app's
records cycle that gates the CIMI retry behavior seen in R75-79.

## Next session plan (ver-81)
1. Trace RIL_REQUEST_OPEN_ICC_APPLICATION for App 1 (ISIM): does the
   framework send it? does rild log it? what returns?
   (logcat + 'requestOpenIccApplication' filter on a forced cycle)
2. If rild fails it: same MD session layer as App 0 — compare the two
   code paths (MD symbols: the open-application request handler).
3. If the framework never asks: UiccController ISIM turn-on flow needs
   the app table fully populated (the 'App index 8 invalid' error
   hints at a table-size hiccup).

## State
- Phone: r79 + vild v4 (unchanged this round — pure observation)
- READY, stable; commits current
