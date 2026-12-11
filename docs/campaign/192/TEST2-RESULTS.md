# Test 2 Results: CCCI Debug Channel Probe
**Date:** 2026-10-26 07:52–07:53
**Image:** r190 (MD5 446572bf, verified on phone)
**Changes:** NONE (read-only probes + setprop for debug logging)

---

## Findings

### F1: Modem does NOT respond to AT on ttyC0 — Confirmed

Extended probe on /dev/ttyC0:
- Port opens successfully (OPEN_OK)
- Sent: AT, AT, ATE0, AT+CGMR, AT+CFUN? with 2-5s waits
- **Captured bytes: 0**
- No response of any kind

Source: TEST2-RESULTS.txt, ttyC0 extended probe section

### F2: ttyC1 AT handshake IS working — Confirmed (from prior Test 1 radio logs)

The gsm0710muxd successfully exchanges AT/ATZ/ATE0 with the modem on
ttyC1 (documented in earlier radio logs). The modem returns OK for
these basic commands.

Interpretation: the AT parser is alive on the muxd channel (ttyC1)
but either ttyC0 is a different protocol, or the modem only accepts
AT on the channel where the mux handshake occurred.

### F3: ttyC2 is held by GPS daemon — Confirmed

Process holder: gps user (fd 25 → /dev/ttyC2). This is a GPS NMEA
output channel, not an AT command channel.

### F4: ccci_monitor accessible but returns no data — Confirmed

The /dev/ccci_monitor device opens but cat produces no output.
It may be an ioctl-only interface.

### F5: debugfs has NO CCCI entries — Confirmed

After mounting debugfs, /sys/kernel/debug/ contains 46 entries
(asoc, binder, usb, etc.) but zero CCCI or modem-related entries.

### F6: MDLogger setprop succeeded but no logs generated — Confirmed

- `debug.mdlogger.Running` set to 1
- emdlogger1 service is "running"
- /sdcard/mtklog/ contains only "aee_exp_backup" (no modem logs)
- The mdlogger may need a service restart or additional configuration

### F7: CCCI kernel processes visible — Confirmed

Kernel threads: ccci_ipc_3, ccci_ipc_5, ccci_ctrl, ccci_sys, ccci_poll
Userspace: ccci_mdinit (PID 397), ccci_fsd (PID 6372)

---

## Updated understanding

The modem's state is more nuanced than "alive" or "dead":

| Layer | Status | Evidence |
|-------|--------|----------|
| Kernel CCCI driver | Running | Kernel threads + devices present |
| Modem boot | Started | +EIND:64 sent |
| Modem FS (ccci_fsd) | Active | NVRAM CALIBRAT reads |
| AT parser (ttyC1) | Partially alive | muxd AT/ATZ/ATE0 handshake works |
| AT parser (ttyC0) | No response | 0 bytes after extended probe |
| AT full readiness | Not reached | +EIND:128 never sent |
| Muxd | Cycling | timeout→watchdog→restart loop |
| RILD | Never initializes | Repeating failure message |

The modem reaches a state where basic AT handshake works on the muxd
channel but full AT readiness (EIND:128) is never achieved.

---

## What this tells us about Hypotheses A and B

Neither hypothesis is confirmed or denied:
- The AT parser being partially alive doesn't tell us about NWSEL state
- The trampoline BX LR bug remains a static-analysis finding without
  runtime confirmation

---

## Next step proposal (Test 3)

The most productive non-destructive next step is **static code analysis**
of the modem binary to trace exactly what condition must be true for
the EIND AT_READY bit (bit 7) to be set. This would tell us:

1. Which function sets the bit
2. What prerequisite conditions it checks
3. Whether any of those prerequisites relate to the SIM subsystem

This requires NO flashing, NO phone changes — only IDA/binary analysis
of r180_base.elf (already loaded).
