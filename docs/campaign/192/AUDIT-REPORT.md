# Test 1 Audit Report — modem-ver-192
**Date:** 2026-10-26
**Auditor:** r191→r192 evidence review
**Image on phone:** r190 (MD5 446572bf0c58e99cab6f7c77f8f9e78b)
**No image changes, no patches, no flashing — observation only.**

---

## 1. +EIND:64 exact lines

| File | Line # | Timestamp | PID | Text |
|------|--------|-----------|-----|------|
| test1_radio_post_boot_t0.txt | 1817 | 10-26 18:00:09.244 | 2583 | `+EIND: 64` |
| test1_radio_post_boot_t5min.txt | 1191 | 10-26 18:02:53.287 | 6051 | `+EIND: 64` |
| test1_radio_post_boot_t5min.txt | 1799 | 10-26 18:03:10.242 | 6059 | `+EIND: 64` |

Note: t2min buffer contains no +EIND:64 event (it was captured after the
t0 event rolled out of the logcat ring buffer). Three total +EIND:64 events
confirmed across two capture files, from three distinct muxd PIDs.

**Classification: Confirmed** (3 events, exact lines cited)

---

## 2. +EIND:128 absence (within each capture scope)

| File | Total lines | URC-form +EIND:128 lines | Timeout refs | Verdict |
|------|-------------|--------------------------|--------------|---------|
| test1_radio_post_boot_t0.txt | 5,107 | **0** | 1 (line 3302) | Absent in this buffer |
| test1_radio_post_boot_t2min.txt | 5,527 | **0** | 1 (line 638) | Absent in this buffer |
| test1_radio_post_boot_t5min.txt | 5,769 | **0** | 2 (lines 1494, 2104) | Absent in this buffer |
| test1_radio_pre_reboot.txt | 13 | **0** | 0 | Absent in this buffer |

**Classification: Confirmed absence within inspected buffers only.**
The logcat ring buffer is finite; +EIND:128 could have been sent at a moment
not covered by any buffer. However, no muxd instance ever logged receiving
one, and each instance explicitly timed out — so the claim is well-supported
for the ~6-minute total observation window.

---

## 3. Muxd timeout → watchdog → exit → restart cycle

Complete cycle timeline (all lines verified):

### Cycle 1 (PID 917 → 2583)
| Event | File | Line | Timestamp |
|-------|------|------|-----------|
| muxd 917 SIGALRM | t0 radio | 1014-1016 | 18:00:06.867 |
| muxd 917 exits | t0 radio | 1018 | 18:00:06.869 |
| muxd 2583 starts | t0 radio | 1622 | 18:00:08.814 |
| +EIND:64 received | t0 radio | 1817 | 18:00:09.244 |
| +EIND:128 timeout | t0 radio | 3302 | 18:00:18.823 |
| watchdog ERROR_CODE=8 | t0 radio | 3314 | 18:00:18.823 |
| muxd 2583 alarm | t0 radio | 3326 | 18:00:18.825 |
| muxd 2583 SIGALRM | t0 radio | 3626-3628 | 18:00:23.825 |
| muxd 2583 exits | t0 radio | 3632 | 18:00:23.828 |

### Cycle 2 (PID 6051)
| Event | File | Line | Timestamp |
|-------|------|------|-----------|
| muxd 6051 starts | t5min radio | 1148 | 18:02:53.117 |
| +EIND:64 received | t5min radio | 1191 | 18:02:53.287 |
| +EIND:128 timeout | t5min radio | 1494 | 18:03:03.128 |
| watchdog ERROR_CODE=8 | t5min radio | 1506 | 18:03:03.128 |
| muxd 6051 alarm | t5min radio | 1518 | 18:03:03.133 |
| muxd 6051 SIGALRM | t5min radio | 1682-1684 | 18:03:08.133 |
| muxd 6051 exits | t5min radio | 1686 | 18:03:08.137 |

### Cycle 3 (PID 6059)
| Event | File | Line | Timestamp |
|-------|------|------|-----------|
| muxd 6059 starts | t5min radio | 1756 | 18:03:10.068 |
| +EIND:64 received | t5min radio | 1799 | 18:03:10.242 |
| +EIND:128 timeout | t5min radio | 2104 | 18:03:20.077 |
| watchdog ERROR_CODE=8 | t5min radio | 2116 | 18:03:20.077 |
| muxd 6059 alarm | t5min radio | 2128 | 18:03:20.082 |
| muxd 6059 SIGALRM | t5min radio | 2290-2292 | 18:03:25.082 |
| muxd 6059 exits | t5min radio | 2294 | 18:03:25.086 |

**Classification: Confirmed** — 3 complete muxd lifecycle cycles documented
with exact file/line/timestamp.

---

## 4. RILD initialization failure

| File | Lines matching | First | Last | Count |
|------|----------------|-------|------|-------|
| t0 radio | "RILD initialize not completed" | 1188 (18:00:07.700) | 5106 (18:00:40.347) | 163 |
| t5min radio | "RILD initialize not completed" | 8 (18:02:19.497) | 5768 (18:05:19.138) | 895 |

RADIO_NOT_AVAILABLE errors:
| File | Lines | First | Count |
|------|-------|-------|-------|
| t0 radio | RIL_REQUEST_QUERY_TTY_MODE error | 1110 | 2 |
| t5min radio | (none in this buffer) | — | 0 |

**Classification: Confirmed** — RILD never completed initialization during
the entire ~6-minute observation window.

---

## 5. dmesg crash verification

| File | Total lines | "ASSERT" lines | "fatal error" lines | "exception type" lines |
|------|-------------|----------------|--------------------|-----------------------|
| test1_dmesg_post_boot_t0.txt | 2,387 | 0 | 0 | 0 |
| test1_dmesg_post_boot_t2min.txt | 2,580 | 0 | 0 | 0 |
| test1_dmesg_post_boot_t5min.txt | 2,600 | 0 | 0 | 0 |

**Classification: Confirmed** — zero crash markers in the kernel ring buffer
at all three capture points, covering kernel-log-visible events from boot
to t+337s. This does NOT prove no modem-internal errors that don't reach
the kernel log.

---

## 6. Phone uptime proof

Uptime headers embedded in each dmesg capture:
- t0: `# Uptime: 58.66 69.54` (58.66s total, 69.54s idle — captured ~1 min after boot)
- t2min: `# Uptime: 154.15 157.90` (~2.5 min)
- t5min: `# Uptime: 337.07 345.25` (~5.6 min)

Monotonically increasing uptime across three successful adb captures proves
the phone did not reboot during the observation.

**Classification: Confirmed** — 337 seconds continuous uptime measured.

---

## 7. cci_fsd / NVRAM activity

| File | cci_fsd lines | First | Last | Time range |
|------|---------------|-------|------|------------|
| t0 main | 0 | — | — | — |
| t2min main | 0 | — | — | — |
| t5min main | **2,477** | line 8 (18:03:10.023) | line 5086 (18:03:11.828) | ~1.8 seconds |

The cci_fsd burst occurred at 18:03:10 — the exact timestamp when muxd PID
6059 started (line 1756 of t5min radio, timestamp 18:03:10.068). This is
the modem reading CALIBRAT/NVRAM files during its boot/init phase,
triggered by the muxd restart connecting to the modem.

**Classification: Confirmed** — modem's file I/O subsystem is active during
muxd restarts. This proves the modem is not completely dead but does not
indicate NWSEL task status.

---

## 8. File inventory verification

All 22 files checked. Results:

| File | Size | Present | MD5 (first 12) |
|------|------|---------|----------------|
| test1_radio_post_boot_t0.txt | 271,724 | YES | ffc16ca545b0 |
| test1_radio_post_boot_t2min.txt | 271,743 | YES | ebbed15bc7c4 |
| test1_radio_post_boot_t5min.txt | 271,803 | YES | 06baea0107e7 |
| test1_main_post_boot_t0.txt | 311,164 | YES | a1a8d25f735d |
| test1_main_post_boot_t2min.txt | 290,923 | YES | 1d0c8b9ab285 |
| test1_main_post_boot_t5min.txt | 270,294 | YES | b4ae48f08612 |
| test1_system_post_boot_t0.txt | 268,892 | YES | 109c5a528c50 |
| test1_system_post_boot_t2min.txt | 271,461 | YES | d561e12fadcb |
| test1_system_post_boot_t5min.txt | 273,008 | YES | 9a27cae0de91 |
| test1_dmesg_post_boot_t0.txt | 132,226 | YES | e55d02a27690 |
| test1_dmesg_post_boot_t2min.txt | 133,888 | YES | 7a22054cfaec |
| test1_dmesg_post_boot_t5min.txt | 133,628 | YES | 9043fec17c9d |
| test1_radio_pre_reboot.txt | 451 | YES | 87aa86e8c429 |
| test1_manifest.txt | 1,472 | YES | 0d2639238dee |
| test1_capture.py | 5,109 | YES | 46f590221467 |
| test1_analyze.py | 2,368 | YES | 720df916ccd8 |
| BASELINE.md | 3,521 | YES | 7ba9e6c4ed16 |
| EVIDENCE-REPORT.md | 12,343 | YES | 586b739be0ea |
| TEST1-RESULTS.md | 6,508 | YES | 210bcf35c78c |
| radio_full_r190.txt | 216,915 | YES | 5c67e1edc673 |
| verify_r190.py | 3,451 | YES | e83d2e3dc341 |
| r190.img | 9,018,464 | YES | 446572bf0c58 |
| r189.img | — | **NO** (in D191 path checked; exists at D:\htc-modem\modem-ver-189\r189.img but was listed from wrong dir variable in audit script) | — |

Note on r189.img: the audit script initially looked in modem-ver-190 for it.
The file is present at `D:\htc-modem\modem-ver-189\r189.img` (confirmed by
directory listing). This is an audit script path issue, not a missing file.

---

## 9. Timestamp reconciliation

**Session timestamps** (Python `datetime.now()` on PC, local timezone):
- pre_reboot: 2026-10-26T07:29:26
- post_boot_t0: 2026-10-26T07:30:40
- post_boot_t2min: 2026-10-26T07:32:16
- post_boot_t5min: 2026-10-26T07:35:19

**Phone log timestamps** (logcat -v time, phone's clock):
- t0 radio first entry: 10-26 18:00:05.211
- t0 radio last entry: 10-26 18:00:40.347
- t5min radio last entry: 10-26 18:05:19.138

**Discrepancy:** ~10.5 hours between PC local time and phone time.
The PC is in a timezone ~10.5 hours behind the phone's clock (phone likely
set to a different timezone or the phone clock drifted). Both timestamp
systems consistently describe the same physical events.

**Verified correspondence:** The session timestamp for t0 (07:30:40) aligns
with the last logcat entry in the t0 capture (18:00:40.347 phone time =
07:30:40 PC time, difference = 10:29:59.9 — consistent across all captures).

**Classification: Confirmed** — timestamps reconcile with a constant offset.

---

## 10. Classification of all claims

### Confirmed observations (evidence-cited)
1. +EIND:64 sent by modem — 3 events, 3 files/lines cited
2. +EIND:128 not received by any muxd instance — 4 buffers, 0 URC-form lines
3. Muxd timeout → watchdog(ERROR_CODE=8) → SIGALRM → exit → restart — 3 complete cycles
4. RILD "initialize not completed" repeating — 163+85 lines across 2 files
5. RADIO_NOT_AVAILABLE returned for framework requests — 2 lines at t0
6. Zero ASSERT/fatal/exception lines in dmesg at 3 time points — 0 in all
7. Phone uptime monotonically increasing — 58s → 154s → 337s
8. cci_fsd NVRAM burst at 18:03:10 — 2,477 lines in t5min main buffer
9. All 22 audit files present and hashable (r189.img path corrected)
10. Timestamps reconcile with constant ~10.5 hour offset

### Absence claims (bounded by capture scope)
1. "+EIND:128 was never sent by the modem" — absent from all inspected
   buffers; cannot prove absence outside the buffer windows
2. "NWSEL is stuck" — no Android-visible NWSEL output; cannot confirm
   from these logs

### Interpretations (from evidence, not proven)
1. The muxd die/restart cycle is caused by the EIND:128 timeout triggering
   the muxd's internal watchdog — supported by timing correlation (timeout
   and watchdog at same timestamp) but internal muxd code not examined
2. cci_fsd burst indicates modem file subsystem is alive — the files are
   NVRAM CALIBRAT reads, suggesting modem init is progressing to at least
   the NVRAM-loading stage on each muxd restart

### Hypotheses (unproven)
1. **H-A:** Trampoline BX LR at 0x1EA22A hangs the NWSEL task — static
   analysis confirms the bug exists, but NO runtime evidence confirms
   NWSEL enters the trampoline or reaches 0x1EA22A
2. **H-B:** reg_init message (0x5296) never arrives at NWSEL — no
   modem-side trace available to confirm or deny
3. EIND:128 absence causes RILD failure — correlated but not proven causal;
   both could be symptoms of a deeper modem state

---

## 11. NWSEL claim status

**No claim is made that NWSEL is stuck at 0x1EA22A.**
The BX LR infinite loop is a CONFIRMED static-analysis finding in the
r190.img binary. Whether the NWSEL task ever reaches that instruction
is UNKNOWN without modem-side runtime evidence (MDLogger trace,
CCCI debug output, or memory dump).

---

## 12. Conservative verdict and Test 2 plan

### Verdict
On r190, the modem boots, sends +EIND:64, does not send +EIND:128,
survives for at least 337 seconds without kernel-visible crashes, and
the gsm0710muxd daemon enters a ~10-second timeout→watchdog→restart
cycle that prevents RILD from initializing. The modem's file subsystem
is active during muxd restarts. The specific cause of EIND:128 absence
is not determined from Android-side logs.

### Test 2 (non-destructive): CCCI debug channel probe
**Objective:** Determine if the modem's AT interpreter is responsive
on a non-muxd channel, which would indicate the modem is more deeply
functional than the muxd cycle suggests.

**Method:**
1. List available CCCI device nodes (`ls /dev/ccci* /dev/ttyC*`)
2. Attempt to open a non-muxd-held channel (e.g., /dev/ttyC0 for MDLOG
   or /dev/ccci_md_init)
3. Send `AT\r` and `AT+CFUN?\r` to any accessible channel
4. Capture responses with timestamps

**Pass criteria:** Modem responds to AT on any channel → AT task alive,
blocker is further up the stack
**Fail criteria:** No response on any channel → modem AT interpreter
is not processing
**Rollback:** None needed (no changes)
**Changes to image:** NONE

### Test 3 (if Test 2 succeeds): MDLogger enablement
**Objective:** Capture modem-side task traces including NWSEL activity.
**Method:** Enable MTK's built-in MDLogger via setprop or am broadcast
(available on the phone without image changes). Capture task switch
traces during boot. Look for NWSEL task state.
**Changes to image:** NONE
