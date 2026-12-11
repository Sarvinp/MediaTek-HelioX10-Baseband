# Round 152 — SIM IO WORKS on r97 right now! The IMSI blocker is
# narrower than believed (modem-ver-152)

## Live evidence (logcat, timestamped)
```
19:06:38.656 > iccIO: SIM_IO_EX 0xb0 0x6fb7 path: 7F20,0,0,15
19:06:38.661 > iccIO: SIM_IO_EX 0xb0 0x6fad path: 3F007F20,0,0,4
19:06:38.817 < SIM_IO_EX IccIoResponse sw1:0x91 sw2:0x34 [SUB0]
```
READ BINARY commands to EFs under MF/DF-GSM (7F20) are **succeeding
right now** (sw 91 = OK + data). The earlier "5 queued" state was
a transient after my rild restarts, not a permanent dead path.

## What this changes
- The MD's SIM IO response path is ALIVE on r97.
- The IMSI failure is specifically in MTK's GET_IMSI request
  (AT+CIMI through the mux → modem_error), NOT in SIM IO.
- AOSP SimRecords reads IMSI from EF 6F07 (under 7F20) **by SIM
  IO** — which works! The reason mImsi stays null is that HTC's
  MTK-flavored SimRecords instead calls the GET_IMSI request.
- **We can read 6F07 ourselves**: iccIO flows through the phone
  binder (iccExchangeSimIO / ITelephony). With root+system uid,
  a small app_process (or even `service call phone <txn>` with
  the right parcel) can issue READ BINARY of 6F07 directly and
  get the IMSI digits — no MD work at all.

## Next session (concrete)
1. Get HTC ITelephony transaction map (boot.oat 62MB — pull and
   grep the method strings / descriptor table) OR brute-force
   `service call phone <txn>` with a crafted IccIO parcel
   (command=176 B0, fileid=0x6F07, path="3F007F20") across the
   txn range, watching for sw 0x91/0x90 + 9-byte IMSI response.
2. Decode the swapped-nibble IMSI digits → write into the
   campaign notes → IMSI obtained without ANY flash.

## State
- Phone: r97 READY, SIM IO confirmed live. No flash this round.
